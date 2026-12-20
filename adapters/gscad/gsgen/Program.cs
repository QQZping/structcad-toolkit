using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using GsRevit;

namespace GsGen
{
    public static class Program
    {
        static CGen Gen = new CGen();
        static CQuake Quake = new CQuake();
        static CWind Wind = new CWind();
        static CMod Mod = new CMod();
        static CMaterial Mat = new CMaterial();
        static CBase Base = new CBase();
        static CBrick Brick = new CBrick();
        static CultureInfo IC = CultureInfo.InvariantCulture;
        static TextWriter Out;

        static float F(string s) { return float.Parse(s, IC); }
        static int I(string s) { return int.Parse(s, IC); }

        static string Fmt(object o)
        {
            if (o is float) return ((float)o).ToString("R", IC);
            return Convert.ToString(o, IC);
        }

        static object Conv(Type t, string v)
        {
            if (t == typeof(float)) return float.Parse(v, IC);
            if (t == typeof(double)) return double.Parse(v, IC);
            if (t == typeof(int)) return int.Parse(v, IC);
            if (t == typeof(short)) return short.Parse(v, IC);
            if (t == typeof(byte)) return byte.Parse(v, IC);
            if (t == typeof(sbyte)) return sbyte.Parse(v, IC);
            if (t == typeof(string)) return v;
            throw new Exception("unsupported field type " + t.Name);
        }

        static void SetFields(object obj, string[] kv)
        {
            Type t = obj.GetType();
            for (int i = 0; i < kv.Length; i++)
            {
                string tok = kv[i];
                int eq = tok.IndexOf('=');
                if (eq <= 0) continue;
                string k = tok.Substring(0, eq);
                string v = tok.Substring(eq + 1);
                FieldInfo fi = t.GetField(k, BindingFlags.Public | BindingFlags.Instance);
                if (fi == null)
                {
                    FieldInfo[] fis = t.GetFields(BindingFlags.Public | BindingFlags.Instance);
                    foreach (FieldInfo f in fis)
                    {
                        if (string.Equals(f.Name, k, StringComparison.OrdinalIgnoreCase)) { fi = f; break; }
                    }
                }
                if (fi == null) { Out.WriteLine("WARN unknown field " + t.Name + "." + k); continue; }
                if (fi.FieldType.IsArray)
                {
                    Type et = fi.FieldType.GetElementType();
                    string[] parts = v.Split(new char[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
                    Array arr = Array.CreateInstance(et, parts.Length);
                    for (int j = 0; j < parts.Length; j++) arr.SetValue(Conv(et, parts[j]), j);
                    fi.SetValue(obj, arr);
                }
                else
                {
                    fi.SetValue(obj, Conv(fi.FieldType, v));
                }
            }
        }

        static void DumpFields(object obj, string tag)
        {
            Type t = obj.GetType();
            StringBuilder sb = new StringBuilder();
            sb.Append(tag);
            foreach (FieldInfo f in t.GetFields(BindingFlags.Public | BindingFlags.Instance))
            {
                object val = f.GetValue(obj);
                if (val is Array)
                {
                    Array a = (Array)val;
                    string[] parts = new string[a.Length];
                    for (int i = 0; i < a.Length; i++) parts[i] = Fmt(a.GetValue(i));
                    sb.Append(" " + f.Name + "=" + string.Join(",", parts));
                }
                else
                {
                    sb.Append(" " + f.Name + "=" + Fmt(val));
                }
            }
            Out.WriteLine(sb.ToString());
        }

        static void PushLoads(IntPtr p, string loads)
        {
            if (p == IntPtr.Zero || string.IsNullOrEmpty(loads)) return;
            foreach (string item in loads.Split(new char[] { ';' }, StringSplitOptions.RemoveEmptyEntries))
            {
                string[] cv = item.Split(':');
                short caseNo = (short)I(cv[0]);
                float q = F(cv[1]);
                sbyte lt = 51;
                sbyte coord = 6;
                float[] pv1 = new float[30];
                float[] pv2 = new float[30];
                CssCadInterface.CGSLoadIOParams lp = default(CssCadInterface.CGSLoadIOParams);
                lp.cGSLoadIOParam.PlainUniForce.chPlainNo = 0;
                lp.cGSLoadIOParam.PlainUniForce.fF = q;
                CssCadInterface.SetGJLoadParam(p, ref lt, ref caseNo, ref coord, ref pv1[0], ref pv2[0], ref lp);
            }
        }

        static void ApplyWallDesign(IntPtr p)
        {
            sbyte chDesignType = -3, chWallPos = -1, chSupportWall = 0, chDownToEarth = -1, chShortWall = -1;
            sbyte chEarthquakeLevel = -1, chDetailQuake = -1, chFEMType = 1, chDefence = 0;
            float fwL = -1f, frL = -1f, fQuasiLive = -1f, fSsaft = -1f, fVertAv = -1f;
            short oConstructOrder = -1;
            sbyte[] chDownCond = new sbyte[] { -1, -1, -1, -1, -1, -1 };
            float[] fDownDisp = new float[6];
            sbyte chPlasticHinge = 1;
            sbyte m_chConcreteClass = -1; float m_fMainSteel = -1f, m_fHoopSteel = -1f, m_fProtectThick = -1f;
            float m_fConcreteRou = -1f, m_fConcreteThermalDilatation = -1f;
            sbyte[] szMark = new sbyte[] { (sbyte)'-', (sbyte)'1', 0 };
            float m_fNetSectionScale = -1f, m_fSteelRou = -1f, m_fSteelThermalDilatation = -1f;
            sbyte m_chBrickType = -1; float m_fBrickClass = -1f, m_fMortarClass = -1f, m_fHollowRat = -1f, m_fMu = 0f;
            CssCadInterface.SetWallDesign(p, ref chDesignType, ref chWallPos, ref chSupportWall, ref chDownToEarth, ref chShortWall,
                ref chEarthquakeLevel, ref chDetailQuake, ref chFEMType, ref chDefence, ref fwL, ref frL, ref fQuasiLive, ref fSsaft,
                ref fVertAv, ref oConstructOrder, ref chDownCond[0], ref fDownDisp[0], ref chPlasticHinge, ref m_chConcreteClass,
                ref m_fMainSteel, ref m_fHoopSteel, ref m_fProtectThick, ref m_fConcreteRou, ref m_fConcreteThermalDilatation,
                ref szMark[0], ref m_fNetSectionScale, ref m_fSteelRou, ref m_fSteelThermalDilatation, ref m_chBrickType,
                ref m_fBrickClass, ref m_fMortarClass, ref m_fHollowRat, ref m_fMu);
        }

        static void ApplySlabDesign(IntPtr p, sbyte loadConduct = 1)
        {
            sbyte chDesignType = -4, chProof = -1, chEarthquakeLevel = 5, chDetailQuake = -1, chFEMType = 1, chDefence = 0;
            float fwL = -1f, frL = -1f, fQuasiLive = -1f, fSsaft = -1f;
            short oConstructOrder = -1; sbyte chElasticComp = 1; float fEdgeBottomRatio = 1.8f;
            sbyte m_chConcreteClass = -1; float m_fMainSteel = -1f, m_fHoopSteel = -1f, m_fProtectThick = -1f;
            float m_fConcreteRou = -1f, m_fConcreteThermalDilatation = -1f;
            sbyte[] szMark = new sbyte[] { (sbyte)'-', (sbyte)'1', 0 };
            float m_fNetSectionScale = -1f, m_fSteelRou = -1f, m_fSteelThermalDilatation = -1f;
            sbyte m_chBrickType = -1; float m_fBrickClass = -1f, m_fMortarClass = -1f, m_fHollowRat = -1f, m_fMu = 0f;
            CssCadInterface.SetSlabDesign(p, ref chDesignType, ref chProof, ref chEarthquakeLevel, ref chDetailQuake, ref chFEMType,
                ref chDefence, ref fwL, ref frL, ref fQuasiLive, ref fSsaft, ref oConstructOrder, ref chElasticComp, ref fEdgeBottomRatio,
                ref loadConduct, ref m_chConcreteClass, ref m_fMainSteel, ref m_fHoopSteel, ref m_fProtectThick, ref m_fConcreteRou,
                ref m_fConcreteThermalDilatation, ref szMark[0], ref m_fNetSectionScale, ref m_fSteelRou, ref m_fSteelThermalDilatation,
                ref m_chBrickType, ref m_fBrickClass, ref m_fMortarClass, ref m_fHollowRat, ref m_fMu);
        }

        static void SetWorkNames()
        {
            string[,] wn = new string[,] {
                {"重力恒载","恒","1"}, {"重力活载","活","3"}, {"土压力","土","2"}, {"水压力","水","2"},
                {"预应力","预","1"}, {"雪荷载","雪","10"}, {"升温","温","6"}, {"降温","温","6"},
                {"人防荷载","人","9"}, {"施工荷载","施","11"}, {"消防荷载","消","13"}, {"积灰荷载","灰","15"},
                {"0度风荷载","风","5"}, {"90度风荷载","风","5"}, {"180度风荷载","风","5"}, {"270度风荷载","风","5"}
            };
            int n = wn.GetLength(0);
            sbyte[] types = new sbyte[n];
            for (int i = 0; i < n; i++) types[i] = sbyte.Parse(wn[i, 2], IC);
            CssCadInterface.SetWorkNum(ref n, ref types[0]);
            for (int i = 0; i < n; i++)
            {
                byte[] nm = Encoding.GetEncoding(936).GetBytes(wn[i, 0]);
                byte[] sm = Encoding.GetEncoding(936).GetBytes(wn[i, 1]);
                sbyte[] a = new sbyte[nm.Length + 1];
                sbyte[] b = new sbyte[sm.Length + 1];
                for (int j = 0; j < nm.Length; j++) a[j] = (sbyte)nm[j];
                for (int j = 0; j < sm.Length; j++) b[j] = (sbyte)sm[j];
                int idx = i;
                CssCadInterface.SetWorkName(ref idx, ref a[0], ref b[0]);
            }
        }

        public static int Main(string[] args)
        {
            Console.OutputEncoding = new UTF8Encoding(false);
            Out = Console.Out;
            if (args.Length < 1)
            {
                Out.WriteLine("usage: GsGen.exe <cmdfile>");
                return 1;
            }
            string[] lines = File.ReadAllLines(args[0], Encoding.GetEncoding(936));
            int lineno = 0;
            foreach (string raw in lines)
            {
                lineno++;
                string line = raw.Trim();
                if (line.Length == 0 || line.StartsWith("#")) continue;
                string[] tk = line.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                string cmd = tk[0].ToUpperInvariant();
                try
                {
                    switch (cmd)
                    {
                        case "INIT":
                            CssCadInterface.InitGSCAD(tk[1]);
                            Out.WriteLine("OK INIT " + tk[1]);
                            break;
                        case "SIZES":
                            Out.WriteLine("SIZE CGSIOParam=" + Marshal.SizeOf(typeof(CssCadInterface.CGSIOParam))
                                + " TGsSectData=" + Marshal.SizeOf(typeof(CssCadInterface.TGsSectData))
                                + " TColumn=" + Marshal.SizeOf(typeof(CssCadInterface.TColumn))
                                + " TBeam=" + Marshal.SizeOf(typeof(CssCadInterface.TBeam))
                                + " TWall=" + Marshal.SizeOf(typeof(CssCadInterface.TWall))
                                + " TSlab=" + Marshal.SizeOf(typeof(CssCadInterface.TSlab))
                                + " TLineSeg=" + Marshal.SizeOf(typeof(CssCadInterface.TLineSeg))
                                + " TGsLayerInfo=" + Marshal.SizeOf(typeof(CssCadInterface.TGsLayerInfo))
                                + " CGSLoadParam=" + Marshal.SizeOf(typeof(CssCadInterface.CGSLoadParam))
                                + " CGSSapGeneralInfrom=" + Marshal.SizeOf(typeof(CssCadInterface.CGSSapGeneralInfrom))
                                + " CMaterialIOParam=" + Marshal.SizeOf(typeof(CssCadInterface.CMaterialIOParam))
                                + " CGSIOParamAxisNo=" + Marshal.SizeOf(typeof(CssCadInterface.CGSIOParamAxisNo)));
                            break;
                        case "GET":
                            {
                                string w = tk[1].ToUpperInvariant();
                                if (w == "GEN") { Gen.GSCADToRevit(); DumpFields(Gen, "GEN"); }
                                else if (w == "QUAKE") { Quake.GSCADToRevit(); DumpFields(Quake, "QUAKE"); }
                                else if (w == "WIND") { Wind.GSCADToRevit(); DumpFields(Wind, "WIND"); }
                                else if (w == "MOD") { Mod.GSCADToRevit(); DumpFields(Mod, "MOD"); }
                                else if (w == "MAT") { Mat.GSCADToRevit(); DumpFields(Mat, "MAT"); }
                                else if (w == "BASE") { Base.GSCADToRevit(); DumpFields(Base, "BASE"); }
                                else if (w == "BRICK") { Brick.GSCADToRevit(); DumpFields(Brick, "BRICK"); }
                                else throw new Exception("unknown GET target " + w);
                            }
                            break;
                        case "SET":
                            {
                                string w = tk[1].ToUpperInvariant();
                                string[] kv = new string[tk.Length - 2];
                                Array.Copy(tk, 2, kv, 0, kv.Length);
                                if (w == "GEN") { SetFields(Gen, kv); Gen.RevitToGSCAD(); }
                                else if (w == "QUAKE") { SetFields(Quake, kv); Quake.RevitToGSCAD(); }
                                else if (w == "WIND") { SetFields(Wind, kv); Wind.RevitToGSCAD(); }
                                else if (w == "MOD") { SetFields(Mod, kv); Mod.RevitToGSCAD(); }
                                else if (w == "MAT") { SetFields(Mat, kv); Mat.RevitToGSCAD(); }
                                else if (w == "BASE") { SetFields(Base, kv); Base.RevitToGSCAD(); }
                                else if (w == "BRICK") { SetFields(Brick, kv); Brick.RevitToGSCAD(); }
                                else throw new Exception("unknown SET target " + w);
                                Out.WriteLine("OK SET " + w);
                            }
                            break;
                        case "WORKNAMES":
                            SetWorkNames();
                            Out.WriteLine("OK WORKNAMES");
                            break;
                        case "LAYERS":
                            {
                                // LAYERS nf heights bounds colClass beamClass slabClass mortar brick tower
                                int nf = I(tk[1]);
                                float[] heights = Array.ConvertAll(tk[2].Split(','), F);
                                int[] bounds = Array.ConvertAll(tk[3].Split(','), I);
                                sbyte[] cc = Array.ConvertAll(tk[4].Split(','), sbyte.Parse);
                                sbyte[] bc = Array.ConvertAll(tk[5].Split(','), sbyte.Parse);
                                sbyte[] sc = Array.ConvertAll(tk[6].Split(','), sbyte.Parse);
                                float[] mortar = Array.ConvertAll(tk[7].Split(','), F);
                                float[] brick = Array.ConvertAll(tk[8].Split(','), F);
                                int[] tower = Array.ConvertAll(tk[9].Split(','), I);
                                CssCadInterface.SetGsSapGeneralInform2(ref nf);
                                int ns = bounds.Length;
                                CssCadInterface.SetStdLayerInform(ref ns, ref bounds[0]);
                                CssCadInterface.SetLayerHeight(ref nf, ref heights[0]);
                                CssCadInterface.SetLayerMatInform(ref cc[0], ref bc[0], ref sc[0], ref mortar[0], ref brick[0], ref tower[0]);
                                Out.WriteLine("OK LAYERS nf=" + nf + " nstd=" + ns);
                            }
                            break;
                        case "AXIS":
                            {
                                CssCadInterface.CGSIOParam io = default(CssCadInterface.CGSIOParam);
                                io.LineSeg.x1 = F(tk[1]); io.LineSeg.y1 = F(tk[2]); io.LineSeg.z1 = 0f;
                                io.LineSeg.x2 = F(tk[3]); io.LineSeg.y2 = F(tk[4]); io.LineSeg.z2 = 0f;
                                io.LineSeg.chGJType = 0; io.LineSeg.fWidth = 0f; io.LineSeg.fOffset = 0f;
                                IntPtr p = CssCadInterface.SetGSData("轴线", ref io);
                                Out.WriteLine("OK AXIS " + (p != IntPtr.Zero ? "1" : "0"));
                            }
                            break;
                        case "COL":
                        case "BEAM":
                            {
                                // cmd x1 y1 z1 x2 y2 z2 angle stype B H U T D F U1 T1 D1 F1 gx gy mat
                                CssCadInterface.CGSIOParam io = default(CssCadInterface.CGSIOParam);
                                float x1 = F(tk[1]), y1 = F(tk[2]), z1 = F(tk[3]);
                                float x2 = F(tk[4]), y2 = F(tk[5]), z2 = F(tk[6]);
                                float ang = F(tk[7]);
                                byte stype = byte.Parse(tk[8], IC);
                                sbyte mat = sbyte.Parse(tk[20], IC);
                                IntPtr p;
                                if (cmd == "COL")
                                {
                                    io.Column.x1 = x1; io.Column.y1 = y1; io.Column.z1 = z1;
                                    io.Column.x2 = x2; io.Column.y2 = y2; io.Column.z2 = z2;
                                    io.Column.fAngle = ang;
                                    io.Column.chIsBeam = 0;
                                    io.Column.sectData.gsSectData.chSectType = stype;
                                    io.Column.sectData.gsSectData.m_chGongYi_X = sbyte.Parse(tk[18], IC);
                                    io.Column.sectData.gsSectData.m_chGongYi_Y = sbyte.Parse(tk[19], IC);
                                    io.Column.sectData.gsSectData.B = F(tk[9]);
                                    io.Column.sectData.gsSectData.H = F(tk[10]);
                                    io.Column.sectData.gsSectData.U = F(tk[11]);
                                    io.Column.sectData.gsSectData.T = F(tk[12]);
                                    io.Column.sectData.gsSectData.D = F(tk[13]);
                                    io.Column.sectData.gsSectData.F = F(tk[14]);
                                    io.Column.sectData.gsSectData.U1 = F(tk[15]);
                                    io.Column.sectData.gsSectData.T1 = F(tk[16]);
                                    io.Column.sectData.gsSectData.D1 = F(tk[17]);
                                    p = CssCadInterface.SetGSData("柱", ref io);
                                }
                                else
                                {
                                    io.Beam.x1 = x1; io.Beam.y1 = y1; io.Beam.z1 = z1;
                                    io.Beam.x2 = x2; io.Beam.y2 = y2; io.Beam.z2 = z2;
                                    io.Beam.fAngle = ang;
                                    io.Beam.sectData.gsSectData.chSectType = stype;
                                    io.Beam.sectData.gsSectData.m_chGongYi_X = sbyte.Parse(tk[18], IC);
                                    io.Beam.sectData.gsSectData.m_chGongYi_Y = sbyte.Parse(tk[19], IC);
                                    io.Beam.sectData.gsSectData.B = F(tk[9]);
                                    io.Beam.sectData.gsSectData.H = F(tk[10]);
                                    io.Beam.sectData.gsSectData.U = F(tk[11]);
                                    io.Beam.sectData.gsSectData.T = F(tk[12]);
                                    io.Beam.sectData.gsSectData.D = F(tk[13]);
                                    io.Beam.sectData.gsSectData.F = F(tk[14]);
                                    io.Beam.sectData.gsSectData.U1 = F(tk[15]);
                                    io.Beam.sectData.gsSectData.T1 = F(tk[16]);
                                    io.Beam.sectData.gsSectData.D1 = F(tk[17]);
                                    p = CssCadInterface.SetGSData("梁", ref io);
                                }
                                if (p != IntPtr.Zero && mat > 0)
                                {
                                    CssCadInterface.CMaterialIOParam m = CssCadInterface.GetAInitMaterial(mat);
                                    if (mat == 6 && tk.Length > 21)
                                    {
                                        m.Concrete.m_chConcreteClass = F(tk[21]);
                                        if (tk.Length > 22) m.Concrete.m_fMainSteel = F(tk[22]);
                                        if (tk.Length > 23) m.Concrete.m_fHoopSteel = F(tk[23]);
                                        if (tk.Length > 24) m.Concrete.m_fProtectThick = F(tk[24]);
                                    }
                                    CssCadInterface.SetMaterial(p, ref m);
                                }
                                Out.WriteLine("OK " + cmd + " " + (p != IntPtr.Zero ? "1" : "0"));
                            }
                            break;
                        case "WALL":
                            {
                                // WALL x1 y1 z1 x2 y2 z2 T mat
                                float x1 = F(tk[1]), y1 = F(tk[2]), z1 = F(tk[3]);
                                float x2 = F(tk[4]), y2 = F(tk[5]), z2 = F(tk[6]);
                                float T = F(tk[7]);
                                sbyte mat = tk.Length > 8 ? sbyte.Parse(tk[8], IC) : (sbyte)0;
                                IntPtr p = CssCadInterface.FormAWall(2, ref x1, ref y1, ref z1, ref x2, ref y2, ref z2, ref T);
                                if (p != IntPtr.Zero && mat > 0)
                                {
                                    CssCadInterface.CMaterialIOParam m = CssCadInterface.GetAInitMaterial(mat);
                                    CssCadInterface.SetMaterial(p, ref m);
                                    ApplyWallDesign(p);
                                }
                                Out.WriteLine("OK WALL " + (p != IntPtr.Zero ? "1" : "0"));
                            }
                            break;
                        case "SLAB":
                            {
                                // SLAB n T [loads=1:q;2:q] x1..xn y1..yn z1..zn
                                int n = I(tk[1]);
                                float T = F(tk[2]);
                                string loads = "";
                                int off = 3;
                                if (tk[off].StartsWith("loads=")) { loads = tk[off].Substring(6); off++; }
                                float[] xs = new float[n], ys = new float[n], zs = new float[n];
                                for (int i = 0; i < n; i++) { xs[i] = F(tk[off + i]); ys[i] = F(tk[off + n + i]); zs[i] = F(tk[off + 2 * n + i]); }
                                int ne = n;
                                IntPtr p = CssCadInterface.FormAPlanSlab(ref ne, ref T, ref xs[0], ref ys[0], ref zs[0]);
                                if (p != IntPtr.Zero) ApplySlabDesign(p, 1);
                                PushLoads(p, loads);
                                Out.WriteLine("OK SLAB " + (p != IntPtr.Zero ? "1" : "0"));
                            }
                            break;
                        case "WRITE":
                            {
                                int stdNo = I(tk[1]);
                                float prec = F(tk[2]);
                                bool ok = CssCadInterface.WriteGSDataEx(stdNo, prec);
                                Out.WriteLine("OK WRITE " + stdNo + " " + (ok ? "1" : "0"));
                            }
                            break;
                        case "DELETEALL":
                            CssCadInterface.DeleteAllGSData();
                            Out.WriteLine("OK DELETEALL");
                            break;
                        case "DONE":
                            CssCadInterface.DeleteGSCAD();
                            Out.WriteLine("OK DONE");
                            break;
                        case "QUIT":
                            Out.WriteLine("OK QUIT");
                            return 0;
                        default:
                            Out.WriteLine("ERR line " + lineno + " unknown cmd " + cmd);
                            return 2;
                    }
                }
                catch (Exception ex)
                {
                    Out.WriteLine("ERR line " + lineno + " " + cmd + ": " + ex.GetType().Name + " " + ex.Message);
                    Out.Flush();
                    return 3;
                }
                Out.Flush();
            }
            Out.WriteLine("EOF");
            return 0;
        }
    }
}
