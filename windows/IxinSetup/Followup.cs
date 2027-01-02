using System;
using System.IO;
using System.Windows.Forms;

namespace IxinSetup
{
    /// <summary>
    /// Réouverture automatique d'IXIN OS Setup à la prochaine ouverture de session Windows, après
    /// « Redémarrer et installer IXIN OS » : si le PC revient sur Windows au lieu de lancer
    /// l'installation (Secure Boot encore activé, firmware qui ignore l'entrée « IXIN OS Setup »),
    /// le programme se rouvre tout seul et explique quoi faire. Tâche planifiée à usage unique,
    /// lancée avec les droits d'administrateur (sans nouvelle demande de Windows).
    /// </summary>
    internal static class Followup
    {
        public const string Argument = "--after-restart";
        private const string TaskName = "IXIN OS Setup";

        private static string CopyPath => Path.Combine(Log.Directory, "IXIN-OS-Setup.exe");

        public static void Arm()
        {
            try
            {
                Log.SecureDirectory();
                string exe = Application.ExecutablePath;
                // Copie dans C:\ProgramData\IXIN : le fichier téléchargé peut être supprimé ou déplacé d'ici là
                if (!string.Equals(Path.GetFullPath(exe), Path.GetFullPath(CopyPath), StringComparison.OrdinalIgnoreCase))
                    File.Copy(exe, CopyPath, true);
                // Définition complète en XML : par défaut, une tâche planifiée ne démarre pas sur batterie
                string xml = Path.Combine(Log.Directory, "tache.xml");
                string user = System.Security.Principal.WindowsIdentity.GetCurrent().User.Value;
                File.WriteAllText(xml, TaskXml(user, CopyPath), System.Text.Encoding.Unicode);
                try
                {
                    BootEntry.Run("schtasks.exe", $"/Create /F /TN \"{TaskName}\" /XML \"{xml}\"");
                }
                finally
                {
                    File.Delete(xml);
                }
                Log.Info("Réouverture automatique d'IXIN OS Setup programmée à la prochaine ouverture de session");
            }
            catch (Exception ex)
            {
                // Confort seulement : le redémarrage n'en dépend pas
                Log.Warn("Réouverture automatique impossible : " + ex.Message);
            }
        }

        private static string TaskXml(string user, string exe)
        {
            return "<?xml version=\"1.0\" encoding=\"UTF-16\"?>" +
                "<Task version=\"1.2\" xmlns=\"http://schemas.microsoft.com/windows/2004/02/mit/task\">" +
                $"<Triggers><LogonTrigger><Enabled>true</Enabled><UserId>{user}</UserId></LogonTrigger></Triggers>" +
                $"<Principals><Principal id=\"Author\"><UserId>{user}</UserId><LogonType>InteractiveToken</LogonType>" +
                "<RunLevel>HighestAvailable</RunLevel></Principal></Principals>" +
                "<Settings><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>" +
                "<StopIfGoingOnBatteries>false</StopIfGoingOnBatteries><ExecutionTimeLimit>PT0S</ExecutionTimeLimit>" +
                "<MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy></Settings>" +
                $"<Actions Context=\"Author\"><Exec><Command>{System.Security.SecurityElement.Escape(exe)}</Command>" +
                $"<Arguments>{Argument}</Arguments></Exec></Actions></Task>";
        }

        public static void Disarm()
        {
            try
            {
                if (BootEntry.Exec("schtasks.exe", $"/Query /TN \"{TaskName}\"", out _) != 0) return;
                BootEntry.Run("schtasks.exe", $"/Delete /F /TN \"{TaskName}\"", check: false);
                Log.Info("Réouverture automatique d'IXIN OS Setup retirée");
            }
            catch (Exception ex)
            {
                Log.Warn("Retrait de la réouverture automatique : " + ex.Message);
            }
        }
    }
}
