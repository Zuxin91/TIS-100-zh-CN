// Applies UTF-8 string replacements to every matching ldstr instruction.
// Input and output are .NET assemblies; the map is a UTF-8 TSV of base64(source)\tbase64(target).
// Build: csc /nologo /r:dnlib.dll /out:PatchAssembly.exe PatchAssembly.cs
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using dnlib.DotNet;
using dnlib.DotNet.Emit;

internal static class PatchAssembly
{
    private static int Main(string[] args)
    {
        if (args.Length != 3)
        {
            Console.Error.WriteLine("Usage: PatchAssembly <input.dll> <map.tsv> <output.dll>");
            return 2;
        }

        string input = args[0];
        string mapPath = args[1];
        string output = args[2];
        var replacements = new Dictionary<string, string>(StringComparer.Ordinal);
        foreach (string line in File.ReadAllLines(mapPath, Encoding.UTF8))
        {
            if (line.Length == 0 || line.StartsWith("#", StringComparison.Ordinal)) continue;
            string[] fields = line.Split('\t');
            if (fields.Length != 2) throw new InvalidDataException("map row is not two TSV fields");
            string source = Encoding.UTF8.GetString(Convert.FromBase64String(fields[0]));
            string target = Encoding.UTF8.GetString(Convert.FromBase64String(fields[1]));
            if (replacements.ContainsKey(source) && replacements[source] != target)
                throw new InvalidDataException("duplicate source key with different translations");
            replacements[source] = target;
        }

        ModuleDefMD module = ModuleDefMD.Load(input);
        var hits = new Dictionary<string, int>(StringComparer.Ordinal);
        foreach (string key in replacements.Keys) hits[key] = 0;
        int linkedStrings = 0;

        foreach (TypeDef type in module.GetTypes())
        {
            foreach (MethodDef method in type.Methods)
            {
                if (!method.HasBody) continue;
                foreach (Instruction instruction in method.Body.Instructions)
                {
                    if (instruction.OpCode.Code != Code.Ldstr) continue;
                    string value = instruction.Operand as string;
                    if (value == null) continue;
                    string translated;
                    if (!replacements.TryGetValue(value, out translated)) continue;
                    instruction.Operand = translated;
                    hits[value] = hits[value] + 1;
                    linkedStrings++;
                }
            }
        }

        int unused = 0;
        foreach (KeyValuePair<string, int> hit in hits)
        {
            // Some map entries are intentionally Lua-only (TIS-NET titles/goals) or
            // case variants used to locate journal strings. They need not appear here.
            if (hit.Value == 0) unused++;
        }

        module.Write(output);
        Console.OutputEncoding = Encoding.UTF8;
        Console.WriteLine("Patched " + linkedStrings + " ldstr references across " + replacements.Count + " strings.");
        Console.WriteLine("Unused map entries: " + unused + " (expected for Lua-only/case-variant keys).");
        return 0;
    }
}
