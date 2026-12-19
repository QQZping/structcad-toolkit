namespace GsRevit;

public class CQuake
{
	public sbyte Mear = 1;

	public float Naf = 7f;

	public sbyte Kd = 2;

	public sbyte Ner = 1;

	public float fHornQuakeMaxValue;

	public float fPeriod;

	public float Gss = 0.05f;

	public sbyte chModeMethod = 1;

	public sbyte numangle = 2;

	public float[] angle = new float[8] { 0f, 90f, 45f, 135f, 0f, 0f, 0f, 0f };

	public byte Nmode = 9;

	public sbyte TwoEq = 1;

	public sbyte Nf = 2;

	public sbyte Nw = 2;

	public float Tc = 0.8f;

	public float Em = 1f;

	public sbyte littleatticnum;

	public short[] littleatticfloorNo = new short[15];

	public float Rt1 = 1f;

	public sbyte px;

	public sbyte iNumVoLayer;

	public short[] iVoLayer = new short[10];

	public sbyte chYield;

	public sbyte chQuakeLevel = 1;

	public sbyte chVertQuake;

	public float[] fMassOffsets = new float[8] { 5f, 5f, 5f, 5f, 5f, 5f, 5f, 5f };

	public float fGam;

	public sbyte chDetailQuake;

	public float fMaxV0Mag = 2f;

	public float fMaxKzColMag = 5f;

	public sbyte chAutoNMode;

	public float fMassRatio = 90f;

	public byte chMaxNmode = 100;

	public float fWalkForce = 0.3f;

	public float fSlabWeight = 4.55f;

	public float fSlabSpan = 10f;

	public sbyte MEar
	{
		get
		{
			return Mear;
		}
		set
		{
			Mear = value;
		}
	}

	public float NAf
	{
		get
		{
			return Naf;
		}
		set
		{
			Naf = value;
		}
	}

	public sbyte KD
	{
		get
		{
			return Kd;
		}
		set
		{
			Kd = value;
		}
	}

	public sbyte NEr
	{
		get
		{
			return Ner;
		}
		set
		{
			Ner = value;
		}
	}

	public float HornQuakeMaxValue
	{
		get
		{
			return fHornQuakeMaxValue;
		}
		set
		{
			fHornQuakeMaxValue = value;
		}
	}

	public float Period
	{
		get
		{
			return fPeriod;
		}
		set
		{
			fPeriod = value;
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

	public sbyte ModeMethod
	{
		get
		{
			return chModeMethod;
		}
		set
		{
			chModeMethod = value;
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

	public byte NMode
	{
		get
		{
			return Nmode;
		}
		set
		{
			Nmode = value;
		}
	}

	public sbyte AutoNMode
	{
		get
		{
			return chAutoNMode;
		}
		set
		{
			chAutoNMode = value;
		}
	}

	public float MassRatio
	{
		get
		{
			return fMassRatio;
		}
		set
		{
			fMassRatio = value;
		}
	}

	public byte MaxNMode
	{
		get
		{
			return chMaxNmode;
		}
		set
		{
			chMaxNmode = value;
		}
	}

	public sbyte TWoEq
	{
		get
		{
			return TwoEq;
		}
		set
		{
			TwoEq = value;
		}
	}

	public sbyte NF
	{
		get
		{
			return Nf;
		}
		set
		{
			Nf = value;
		}
	}

	public sbyte NW
	{
		get
		{
			return Nw;
		}
		set
		{
			Nw = value;
		}
	}

	public float TC
	{
		get
		{
			return Tc;
		}
		set
		{
			Tc = value;
		}
	}

	public float EM
	{
		get
		{
			return Em;
		}
		set
		{
			Em = value;
		}
	}

	public sbyte Littleatticnum
	{
		get
		{
			return littleatticnum;
		}
		set
		{
			littleatticnum = value;
		}
	}

	public short[] LittleatticfloorNo
	{
		get
		{
			return littleatticfloorNo;
		}
		set
		{
			littleatticfloorNo = value;
		}
	}

	public float RT1
	{
		get
		{
			return Rt1;
		}
		set
		{
			Rt1 = value;
		}
	}

	public sbyte Px
	{
		get
		{
			return px;
		}
		set
		{
			px = value;
		}
	}

	public sbyte NumVoLayer
	{
		get
		{
			return iNumVoLayer;
		}
		set
		{
			iNumVoLayer = value;
		}
	}

	public short[] VoLayer
	{
		get
		{
			return iVoLayer;
		}
		set
		{
			iVoLayer = value;
		}
	}

	public sbyte Yield
	{
		get
		{
			return chYield;
		}
		set
		{
			chYield = value;
		}
	}

	public sbyte QuakeLevel
	{
		get
		{
			return chQuakeLevel;
		}
		set
		{
			chQuakeLevel = value;
		}
	}

	public sbyte VertQuake
	{
		get
		{
			return chVertQuake;
		}
		set
		{
			chVertQuake = value;
		}
	}

	public float[] MassOffsets
	{
		get
		{
			return fMassOffsets;
		}
		set
		{
			fMassOffsets = value;
		}
	}

	public float Gam
	{
		get
		{
			return fGam;
		}
		set
		{
			fGam = value;
		}
	}

	public sbyte DetailQuake
	{
		get
		{
			return chDetailQuake;
		}
		set
		{
			chDetailQuake = value;
		}
	}

	public float MaxV0Mag
	{
		get
		{
			return fMaxV0Mag;
		}
		set
		{
			fMaxV0Mag = value;
		}
	}

	public float MaxKzColMag
	{
		get
		{
			return fMaxKzColMag;
		}
		set
		{
			fMaxKzColMag = value;
		}
	}

	public float WalkForce
	{
		get
		{
			return fWalkForce;
		}
		set
		{
			fWalkForce = value;
		}
	}

	public float SlabWeight
	{
		get
		{
			return fSlabWeight;
		}
		set
		{
			fSlabWeight = value;
		}
	}

	public float SlabSpan
	{
		get
		{
			return fSlabSpan;
		}
		set
		{
			fSlabSpan = value;
		}
	}

	public void RevitToGSCAD()
	{
		CssCadInterface.SetGsSapQuakeInform(ref Mear, ref Naf, ref Kd, ref Ner, ref fHornQuakeMaxValue, ref fPeriod, ref Gss, ref chModeMethod, ref numangle, ref angle[0], ref Nmode, ref TwoEq, ref Nf, ref Nw, ref Tc, ref Em, ref littleatticnum, ref littleatticfloorNo[0], ref Rt1, ref px, ref iNumVoLayer, ref iVoLayer[0], ref chYield, ref chQuakeLevel, ref chVertQuake, ref fMassOffsets[0], ref fGam, ref chDetailQuake, ref fMaxV0Mag, ref fMaxKzColMag, ref chAutoNMode, ref fMassRatio, ref chMaxNmode, ref fWalkForce, ref fSlabWeight, ref fSlabSpan);
	}

	public void GSCADToRevit()
	{
		CssCadInterface.GetGsSapQuakeInform(ref Mear, ref Naf, ref Kd, ref Ner, ref fHornQuakeMaxValue, ref fPeriod, ref Gss, ref chModeMethod, ref numangle, ref angle[0], ref Nmode, ref TwoEq, ref Nf, ref Nw, ref Tc, ref Em, ref littleatticnum, ref littleatticfloorNo[0], ref Rt1, ref px, ref iNumVoLayer, ref iVoLayer[0], ref chYield, ref chQuakeLevel, ref chVertQuake, ref fMassOffsets[0], ref fGam, ref chDetailQuake, ref fMaxV0Mag, ref fMaxKzColMag, ref chAutoNMode, ref fMassRatio, ref chMaxNmode, ref fWalkForce, ref fSlabWeight, ref fSlabSpan);
	}
}
