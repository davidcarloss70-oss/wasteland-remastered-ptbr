using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

internal static class Iniciar
{
    [STAThread]
    private static void Main()
    {
        string pasta = AppDomain.CurrentDomain.BaseDirectory;
        string python = Path.Combine(pasta, "runtime", "pythonw.exe");
#if EDITOR
        string entrada = "editor.py";
#else
        string entrada = "instalador.py";
#endif
        string script = Path.Combine(pasta, "aplicativo", entrada);
        try
        {
            if (!File.Exists(python) || !File.Exists(script))
                throw new IOException("Extraia todos os arquivos do ZIP para a mesma pasta.");
            var processo = new ProcessStartInfo(python, "-I \"" + script + "\"")
            {
                WorkingDirectory = pasta,
                UseShellExecute = false
            };
            // -I exclui o diretório do script. runpy repõe somente a pasta empacotada.
            processo.Arguments = "-I -c \"import runpy,sys; from pathlib import Path; " +
                "sys.path.insert(0,str(Path(sys.argv[1]).parent)); " +
                "runpy.run_path(sys.argv[1],run_name='__main__')\" \"" + script + "\"";
            using (Process filho = Process.Start(processo))
            {
                filho.WaitForExit();
                if (filho.ExitCode != 0)
                    throw new IOException("O aplicativo terminou com o código " + filho.ExitCode + ".");
            }
        }
        catch (Exception erro)
        {
            MessageBox.Show(erro.Message, "Wasteland Remastered PT-BR",
                MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }
}
