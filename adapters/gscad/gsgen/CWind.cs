namespace GsRevit;

public class CWind
{
	public sbyte Mwin = 1;

	public float[] Mbwl = new float[8] { 0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 0.5f };

	public float fHeigh;

	public sbyte Srg = 2;

	public sbyte Ndss = 1;

	public short Hf1 = 2;

	public float[] Sc1 = new float[8] { 1.3f, 1.3f, 1.3f, 1.3f, 1.3f, 1.3f, 1.3f, 1.3f };

	public short Hf2;

	public float[] Sc2 = new float[8];

	public short Hf3;

	public float[] Sc3 = new float[8];

	public float[] fT = new float[8];

	public sbyte numangle = 4;

	public float[] angle = new float[8] { 0f, 90f, 180f, 270f, 0f, 0f, 0f, 0f };

	public float Gss = 0.05f;

	public sbyte chCrossWind;

	public float fSt = 0.2f;

	public float[] MbwlConfort = new float[8] { 0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 0.5f, 0.5f };

	public float GssConfort = 0.02f;

	public float fWindMagCoef = 1f;

	public sbyte chStructSectType = 1;

	public float[] fbBs = new float[8];

	public sbyte chTortWind;

	public sbyte chWindVibrat;

	public sbyte MWin
	{
		get
		{
			return Mwin;
		}
		set
		{
			Mwin = value;
		}
	}

	public float[] MBwl
	{
		get
		{
			return Mbwl;
		}
		set
		{
			Mbwl = value;
		}
	}

	public float Heigh
	{
		get
		{
			return fHeigh;
		}
		set
		{
			fHeigh = value;
		}
	}

	public sbyte SRg
	{
		get
		{
			return Srg;
		}
		set
		{
			Srg = value;
		}
	}

	public sbyte NDss
	{
		get
		{
			return Ndss;
		}
		set
		{
			Ndss = value;
		}
	}

	public short HF1
	{
		get
		{
			return Hf1;
		}
		set
		{
			Hf1 = value;
		}
	}

	public float[] SC1
	{
		get
		{
			return Sc1;
		}
		set
		{
			Sc1 = value;
		}
	}

	public short HF2
	{
		get
		{
			return Hf2;
		}
		set
		{
			Hf2 = value;
		}
	}

	public float[] SC2
	{
		get
		{
			return Sc2;
		}
		set
		{
			Sc2 = value;
		}
	}

	public short HF3
	{
		get
		{
			return Hf3;
		}
		set
		{
			Hf3 = value;
		}
	}

	public float[] SC3
	{
		get
		{
			return Sc3;
		}
		set
		{
			Sc3 = value;
		}
	}

	public float[] T
	{
		get
		{
			return fT;
		}
		set
		{
			fT = value;
		}
	}

	public sbyte Numangle
	{
		get
		{
			return numangle;
		}
		set
		{
			numangle = value;
		}
	}

	public float[] Angle
	{
		get
		{
			return angle;
		}
		set
		{
			angle = value;
		}
	}

	public float GSs
	{
		get
		{
			return Gss;
		}
		set
		{
			Gss = value;
		}
	}

	public sbyte CrossWind
	{
		get
		{
			return chCrossWind;
		}
		set
		{
			chCrossWind = value;
		}
	}

	public float St
	{
		get
		{
			return fSt;
		}
		set
		{
			fSt = value;
		}
	}

	public float[] MBwlConfort
	{
		get
		{
			return MbwlConfort;
		}
		set
		{
			MbwlConfort = value;
		}
	}

	public float GSsConfort
	{
		get
		{
			return GssConfort;
		}
		set
		{
			GssConfort = value;
		}
	}

	public float WindMagCoef
	{
		get
		{
			return fWindMagCoef;
		}
		set
		{
			fWindMagCoef = value;
		}
	}

	public sbyte StructSectType
	{
		get
		{
			return chStructSectType;
		}
		set
		{
			chStructSectType = value;
		}
	}

	public float[] bBs
	{
		get
		{
			return fbBs;
		}
		set
		{
			fbBs = value;
		}
	}

	public sbyte TortWind
	{
		get
		{
			return chTortWind;
		}
		set
		{
			chTortWind = value;
		}
	}

	public sbyte WindVibrat
	{
		get
		{
			return chWindVibrat;
		}
		set
		{
			chWindVibrat = value;
		}
	}

	public void RevitToGSCAD()
	{
		CssCadInterface.SetGsSapWindInform(ref Mwin, ref Mbwl[0], ref fHeigh, ref Srg, ref Ndss, ref Hf1, ref Sc1[0], ref Hf2, ref Sc2[0], ref Hf3, ref Sc3[0], ref fT[0], ref numangle, ref angle[0], ref Gss, ref chCrossWind, ref fSt, ref MbwlConfort[0], ref GssConfort, ref fWindMagCoef, ref chStructSectType, ref fbBs[0], ref chTortWind, ref chWindVibrat);
	}

	public void GSCADToRevit()
	{
		CssCadInterface.GetGsSapWindInform(ref Mwin, ref Mbwl[0], ref fHeigh, ref Srg, ref Ndss, ref Hf1, ref Sc1[0], ref Hf2, ref Sc2[0], ref Hf3, ref Sc3[0], ref fT[0], ref numangle, ref angle[0], ref Gss, ref chCrossWind, ref fSt, ref MbwlConfort[0], ref GssConfort, ref fWindMagCoef, ref chStructSectType, ref fbBs[0], ref chTortWind, ref chWindVibrat);
	}
}
