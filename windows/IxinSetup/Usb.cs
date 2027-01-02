using System;
using System.Collections;
using System.Collections.Generic;
using System.ComponentModel;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Threading;

namespace IxinSetup
{
    /// <summary>Clé USB (ou carte mémoire) branchée sur le PC.</summary>
    internal sealed class UsbDisk
    {
        public int Number;
        public string Name;
        public long Size;
        public string Letters;   // « E:, F: » ou vide

        public override string ToString() =>
            $"{Name} — {Facts.Gb(Size)}" + (Letters.Length > 0 ? $" ({Letters})" : "");
    }

    /// <summary>
    /// Crée la clé USB d'installation d'IXIN OS : l'ISO vérifiée est copiée telle quelle sur la clé
    /// (image hybride, démarre en UEFI 64 et 32 bits et en BIOS), puis relue pour contrôle.
    /// </summary>
    internal static class Usb
    {
        public const long MaxSize = 300L << 30;   // au-delà, c'est un disque de sauvegarde plutôt qu'une clé
        private const int Chunk = 4 << 20;

        /// <summary>Clés USB et cartes mémoire utilisables, jamais le disque de Windows ni un gros disque externe.</summary>
        public static List<UsbDisk> List(long needed)
        {
            var found = new List<UsbDisk>();
            foreach (var o in Ps.Run(@"
Get-Disk | Where-Object { $_.BusType -in 'USB','SD','MMC' -and -not $_.IsBoot -and -not $_.IsSystem -and -not $_.IsReadOnly } | ForEach-Object {
    $letters = @(Get-Partition -DiskNumber $_.Number -ErrorAction SilentlyContinue | Where-Object DriveLetter | ForEach-Object { ""$($_.DriveLetter):"" })
    [pscustomobject]@{ Number = $_.Number; Name = $_.FriendlyName; Size = $_.Size; Letters = $letters -join ', ' }
}"))
            {
                var d = new UsbDisk
                {
                    Number = (int)Ps.Long(o, "Number"), Name = Ps.Str(o, "Name").Trim(),
                    Size = Ps.Long(o, "Size"), Letters = Ps.Str(o, "Letters"),
                };
                if (d.Size >= needed && d.Size <= MaxSize) found.Add(d);
                else Log.Info($"Disque amovible non proposé : {d}");
            }
            return found;
        }

        // ── accès direct au disque ─────────────────────────────────────────────

        [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
        private static extern IntPtr CreateFileW(string name, uint access, uint share, IntPtr security, uint disposition, uint flags, IntPtr template);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool WriteFile(IntPtr handle, IntPtr buffer, int count, out int written, IntPtr overlapped);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool ReadFile(IntPtr handle, IntPtr buffer, int count, out int read, IntPtr overlapped);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool SetFilePointerEx(IntPtr handle, long distance, out long position, uint method);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool DeviceIoControl(IntPtr handle, uint code, IntPtr input, int inputSize, IntPtr output, int outputSize, out int returned, IntPtr overlapped);

        [DllImport("kernel32.dll")]
        private static extern bool CloseHandle(IntPtr handle);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern IntPtr VirtualAlloc(IntPtr address, IntPtr size, uint type, uint protect);

        [DllImport("kernel32.dll")]
        private static extern bool VirtualFree(IntPtr address, IntPtr size, uint type);

        private static IntPtr Open(int disk)
        {
            // FILE_FLAG_NO_BUFFERING | FILE_FLAG_WRITE_THROUGH : ce qui est relu vient bien de la clé
            for (int i = 0; ; i++)
            {
                var h = CreateFileW(@"\\.\PhysicalDrive" + disk, 0xC0000000, 3, IntPtr.Zero, 3, 0xA0000000, IntPtr.Zero);
                if (h != new IntPtr(-1)) return h;
                int error = Marshal.GetLastWin32Error();
                if (i >= 10) throw new SetupException("La clé USB est inaccessible : " + new Win32Exception(error).Message);
                Thread.Sleep(500);
            }
        }

        private static void Seek(IntPtr h, long offset)
        {
            if (!SetFilePointerEx(h, offset, out _, 0)) throw Failed("positionnement");
        }

        private static SetupException Failed(string what)
        {
            int error = Marshal.GetLastWin32Error();
            return new SetupException($"La clé USB ne répond pas correctement ({what}) : {new Win32Exception(error).Message}\n\n" +
                                      "Débranchez-la, rebranchez-la sur une autre prise du PC et réessayez ; si l'erreur revient, utilisez une autre clé.");
        }

        /// <summary>Efface le disque puis y copie l'ISO ; relit tout et compare l'empreinte.</summary>
        public static void Write(int disk, long size, string iso, string sha256, IProgress<string> step, IProgress<Transfer> progress, CancellationToken ct)
        {
            long length = new FileInfo(iso).Length;
            step.Report("Effacement de la clé USB…");
            Ps.Run(@"param([int]$Disk, [long]$Size)
$d = Get-Disk -Number $Disk
if ($d.Size -ne $Size) { throw 'La clé USB a changé depuis son choix : recommencez.' }
if ($d.IsBoot -or $d.IsSystem) { throw 'Ce disque est celui de Windows.' }
if ($d.PartitionStyle -ne 'RAW') { Clear-Disk -Number $Disk -RemoveData -RemoveOEM -Confirm:$false }
Update-Disk -Number $Disk -ErrorAction SilentlyContinue", new Hashtable { ["Disk"] = disk, ["Size"] = size });

            var buffer = VirtualAlloc(IntPtr.Zero, new IntPtr(Chunk), 0x3000, 0x04);
            if (buffer == IntPtr.Zero) throw new SetupException("Mémoire insuffisante.");
            var handle = Open(disk);
            try
            {
                step.Report("Copie d'IXIN OS sur la clé USB…");
                // Le début (table des partitions) est écrit en dernier : Windows n'essaie pas d'ouvrir une clé
                // à moitié écrite, et une copie interrompue ne laisse pas une clé qui semble bonne.
                using (var input = new FileStream(iso, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20))
                {
                    var managed = new byte[Chunk];
                    var started = DateTime.UtcNow;
                    for (long offset = Chunk; offset < length; offset += Chunk)
                    {
                        ct.ThrowIfCancellationRequested();
                        WriteChunk(handle, input, offset, managed, buffer);
                        Report(progress, "Copie sur la clé USB", Math.Min(offset + Chunk, length), length, started);
                    }
                    WriteChunk(handle, input, 0, managed, buffer);
                }

                step.Report("Vérification de la clé USB…");
                using (var sha = SHA256.Create())
                {
                    var managed = new byte[Chunk];
                    var started = DateTime.UtcNow;
                    Seek(handle, 0);
                    for (long done = 0; done < length;)
                    {
                        ct.ThrowIfCancellationRequested();
                        if (!ReadFile(handle, buffer, Chunk, out int read, IntPtr.Zero) || read == 0) throw Failed("lecture");
                        int n = (int)Math.Min(read, length - done);
                        Marshal.Copy(buffer, managed, 0, n);
                        sha.TransformBlock(managed, 0, n, null, 0);
                        done += n;
                        Report(progress, "Vérification de la clé USB", done, length, started);
                    }
                    sha.TransformFinalBlock(managed, 0, 0);
                    string got = BitConverter.ToString(sha.Hash).Replace("-", "").ToLowerInvariant();
                    if (!got.Equals(sha256, StringComparison.OrdinalIgnoreCase))
                        throw new SetupException("La clé USB n'a pas gardé correctement ce qui a été copié : elle est défectueuse, ou sa vraie " +
                                                 "capacité est plus petite qu'annoncé. Utilisez une autre clé.");
                }
                DeviceIoControl(handle, 0x00070140, IntPtr.Zero, 0, IntPtr.Zero, 0, out _, IntPtr.Zero);   // IOCTL_DISK_UPDATE_PROPERTIES
            }
            finally
            {
                CloseHandle(handle);
                VirtualFree(buffer, IntPtr.Zero, 0x8000);
            }
            Log.Info($"Clé USB créée et vérifiée (disque {disk})");
        }

        private static void WriteChunk(IntPtr handle, Stream input, long offset, byte[] managed, IntPtr buffer)
        {
            input.Position = offset;
            int n = 0, r;
            while (n < managed.Length && (r = input.Read(managed, n, managed.Length - n)) > 0) n += r;
            int padded = (n + 4095) / 4096 * 4096;   // écriture par secteurs entiers
            Array.Clear(managed, n, padded - n);
            Marshal.Copy(managed, 0, buffer, padded);
            Seek(handle, offset);
            if (!WriteFile(handle, buffer, padded, out int written, IntPtr.Zero) || written != padded) throw Failed("écriture");
        }

        private static void Report(IProgress<Transfer> progress, string stage, long done, long total, DateTime started)
        {
            progress?.Report(new Transfer
            {
                Stage = stage, Done = done, Total = total,
                BytesPerSecond = done / Math.Max(1, (DateTime.UtcNow - started).TotalSeconds),
            });
        }
    }
}
