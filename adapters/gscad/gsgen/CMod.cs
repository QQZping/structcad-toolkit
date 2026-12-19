namespace GsRevit;

public class CMod
{
	public float Blz = 0.6f;

	public float Bk = 2f;

	public float Bk800 = 1.5f;

	public float Bt = 0.8f;

	public float Bm = 1f;

	public float Tb = 0.4f;

	public float fBeamEqMag = 1.25f;

	public sbyte Live;

	public sbyte iMaxArange = 1;

	public float frG = 1.3f;

	public float frWater = 1.35f;

	public float frL = 1.5f;

	public float fwL = 0.7f;

	public float fwLRoof = 0.7f;

	public float fQuakeLiveDis = 0.5f;

	public float frC = 1.5f;

	public float fwC = 0.7f;

	public float frEC;

	public float frT = 1.5f;

	public float fwT = 0.6f;

	public float frS = 1.5f;

	public float fwS = 0.7f;

	public float frW = 1.5f;

	public float fwW = 0.6f;

	public float frEH = 1.4f;

	public float frEV = 0.5f;

	public float fQuasiLive = 0.4f;

	public float fQuasiLiveRoof = 0.4f;

	public float fQuasiCrane = 0.5f;

	public float fQuasiSnow = 0.2f;

	public float[] fLiveDiscounts = new float[6] { 1f, 0.85f, 0.7f, 0.65f, 0.6f, 0.55f };

	public float fLiveMagCoef = 1f;

	public float fCastColWallMagCoef = 1.1f;

	public sbyte chCombEqWind;

	public float BLz
	{
		get
		{
			return Blz;
		}
		set
		{
			Blz = value;
		}
	}

	public float BK
	{
		get
		{
			return Bk;
		}
		set
		{
			Bk = value;
		}
	}

	public float BK800
	{
		get
		{
			return Bk800;
		}
		set
		{
			Bk800 = value;
		}
	}

	public float BT
	{
		get
		{
			return Bt;
		}
		set
		{
			Bt = value;
		}
	}

	public float BM
	{
		get
		{
			return Bm;
		}
		set
		{
			Bm = value;
		}
	}

	public float TB
	{
		get
		{
			return Tb;
		}
		set
		{
			Tb = value;
		}
	}

	public float BeamEqMag
	{
		get
		{
			return fBeamEqMag;
		}
		set
		{
			fBeamEqMag = value;
		}
	}

	public sbyte LIve
	{
		get
		{
			return Live;
		}
		set
		{
			Live = value;
		}
	}

	public sbyte MaxArange
	{
		get
		{
			return iMaxArange;
		}
		set
		{
			iMaxArange = value;
		}
	}

	public float rG
	{
		get
		{
			return frG;
		}
		set
		{
			frG = value;
		}
	}

	public float rWater
	{
		get
		{
			return frWater;
		}
		set
		{
			frWater = value;
		}
	}

	public float rL
	{
		get
		{
			return frL;
		}
		set
		{
			frL = value;
		}
	}

	public float wL
	{
		get
		{
			return fwL;
		}
		set
		{
			fwL = value;
		}
	}

	public float wLRoof
	{
		get
		{
			return fwLRoof;
		}
		set
		{
			fwLRoof = value;
		}
	}

	public float QuakeLiveDis
	{
		get
		{
			return fQuakeLiveDis;
		}
		set
		{
			fQuakeLiveDis = value;
		}
	}

	public float rC
	{
		get
		{
			return frC;
		}
		set
		{
			frC = value;
		}
	}

	public float wC
	{
		get
		{
			return fwC;
		}
		set
		{
			fwC = value;
		}
	}

	public float rEC
	{
		get
		{
			return frEC;
		}
		set
		{
			frEC = value;
		}
	}

	public float rT
	{
		get
		{
			return frT;
		}
		set
		{
			frT = value;
		}
	}

	public float wT
	{
		get
		{
			return fwT;
		}
		set
		{
			fwT = value;
		}
	}

	public float rS
	{
		get
		{
			return frS;
		}
		set
		{
			frS = value;
		}
	}

	public float wS
	{
		get
		{
			return fwS;
		}
		set
		{
			fwS = value;
		}
	}

	public float rW
	{
		get
		{
			return frW;
		}
		set
		{
			frW = value;
		}
	}

	public float wW
	{
		get
		{
			return fwW;
		}
		set
		{
			fwW = value;
		}
	}

	public float rEH
	{
		get
		{
			return frEH;
		}
		set
		{
			frEH = value;
		}
	}

	public float rEV
	{
		get
		{
			return frEV;
		}
		set
		{
			frEV = value;
		}
	}

	public float QuasiLive
	{
		get
		{
			return fQuasiLive;
		}
		set
		{
			fQuasiLive = value;
		}
	}

	public float QuasiLiveRoof
	{
		get
		{
			return fQuasiLiveRoof;
		}
		set
		{
			fQuasiLiveRoof = value;
		}
	}

	public float QuasiCrane
	{
		get
		{
			return fQuasiCrane;
		}
		set
		{
			fQuasiCrane = value;
		}
	}

	public float QuasiSnow
	{
		get
		{
			return fQuasiSnow;
		}
		set
		{
			fQuasiSnow = value;
		}
	}

	public float[] LiveDiscounts
	{
		get
		{
			return fLiveDiscounts;
		}
		set
		{
			fLiveDiscounts = value;
		}
	}

	public float LiveMagCoef
	{
		get
		{
			return fLiveMagCoef;
		}
		set
		{
			fLiveMagCoef = value;
		}
	}

	public float CastColWallMagCoef
	{
		get
		{
			return fCastColWallMagCoef;
		}
		set
		{
			fCastColWallMagCoef = value;
		}
	}

	public sbyte CombEqWind
	{
		get
		{
			return chCombEqWind;
		}
		set
		{
			chCombEqWind = value;
		}
	}

	public void RevitToGSCAD()
	{
		CssCadInterface.SetGsSapModInform(ref Blz, ref Bk, ref Bk800, ref Bt, ref Bm, ref Tb, ref fBeamEqMag, ref Live, ref iMaxArange, ref frG, ref frWater, ref frL, ref fwL, ref fwLRoof, ref fQuakeLiveDis, ref frC, ref fwC, ref frEC, ref frT, ref fwT, ref frS, ref fwS, ref frW, ref fwW, ref frEH, ref frEV, ref fQuasiLive, ref fQuasiLiveRoof, ref fQuasiCrane, ref fQuasiSnow, ref fLiveDiscounts[0], ref fLiveMagCoef, ref fCastColWallMagCoef, ref chCombEqWind);
	}

	public void GSCADToRevit()
	{
		CssCadInterface.GetGsSapModInform(ref Blz, ref Bk, ref Bk800, ref Bt, ref Bm, ref Tb, ref fBeamEqMag, ref Live, ref iMaxArange, ref frG, ref frWater, ref frL, ref fwL, ref fwLRoof, ref fQuakeLiveDis, ref frC, ref fwC, ref frEC, ref frT, ref fwT, ref frS, ref fwS, ref frW, ref fwW, ref frEH, ref frEV, ref fQuasiLive, ref fQuasiLiveRoof, ref fQuasiCrane, ref fQuasiSnow, ref fLiveDiscounts[0], ref fLiveMagCoef, ref fCastColWallMagCoef, ref chCombEqWind);
	}
}
