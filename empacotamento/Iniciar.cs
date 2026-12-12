using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]
[assembly: AssemblyProduct("Wasteland Remastered PT-BR")]

internal static class Iniciar
{
    [STAThread]
    private static void Main()
    {
        string pasta = null;
        try
        {
            using (Stream dados = Assembly.GetExecutingAssembly().GetManifestResourceStream("pacote"))
            using (var arquivo = new ZipArchive(dados, ZipArchiveMode.Read))
            {
                int maior = 0;
                foreach (var item in arquivo.Entries)
                    maior = Math.Max(maior, item.FullName.Length);
                foreach (string raiz in new[] { Environment.GetEnvironmentVariable("TMP"),
                    Environment.GetEnvironmentVariable("TEMP"),
                    Environment.GetEnvironmentVariable("LOCALAPPDATA") })
                {
                    if (String.IsNullOrEmpty(raiz) || !Path.IsPathRooted(raiz)) continue;
                    string caminho = Path.Combine(raiz, "WL-" + Guid.NewGuid().ToString("N").Substring(0, 16));
                    if (caminho.Length + maior + 1 >= 248) continue;
                    try { Directory.CreateDirectory(caminho); }
                    catch (UnauthorizedAccessException) { continue; }
                    catch (IOException) { continue; }
                    pasta = caminho;
                    break;
                }
                if (pasta == null)
                    throw new IOException("Não há uma pasta temporária curta com permissão de gravação. Confira TEMP e TMP.");
                arquivo.ExtractToDirectory(pasta);
            }
            string python = Path.Combine(pasta, "runtime", "pythonw.exe");
            string script = Path.Combine(pasta, "aplicativo", "editor.py");
            var processo = new ProcessStartInfo(python)
            {
                WorkingDirectory = pasta,
                UseShellExecute = false
            };
            processo.EnvironmentVariables.Remove("TCL_LIBRARY");
            processo.EnvironmentVariables.Remove("TK_LIBRARY");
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
            Environment.ExitCode = 1;
        }
        finally
        {
            try { if (pasta != null) Directory.Delete(pasta, true); }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }
    }
}
