using System;
using System.IO;
using System.Text;

// Reads disposable fixtures only; no Unity initialization or game writes.
public static class MonoTableSeparatorProbe
{
    public static int Main(string[] args)
    {
        if (args.Length != 1) return 64;
        foreach (string name in new[] { "plain", "lf", "cr", "crlf", "nel", "ls", "ps", "vt", "ff" })
        {
            string[] rows = File.ReadAllLines(Path.Combine(args[0], name + ".txt"));
            Console.Write(name + ":" + rows.Length);
            foreach (string row in rows)
            {
                StringBuilder units = new StringBuilder();
                foreach (char unit in row) units.Append(((int)unit).ToString("X4"));
                Console.Write(":" + units);
            }
            Console.WriteLine();
        }
        return 0;
    }
}
