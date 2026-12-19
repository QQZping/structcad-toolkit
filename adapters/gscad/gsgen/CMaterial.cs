namespace GsRevit;

public class CMaterial
{
	public float Gc = 25f;

	public float FIb = 360f;

	public float FJb = 360f;

	public float FIc = 360f;

	public float FJc = 360f;

	public float FIw = 360f;

	public float FJwh = 360f;

	public float fSlabSteel = 360f;

	public float wallDensity = 360f;

	public float Gs = 78f;

	public sbyte chSteelNo = 1;

	public sbyte chSectionSteelNo = 1;

	public float Rn = 0.95f;

	public short Aca = 30;

	public short Bcb = 25;

	public short iWallProtect = 20;

	public short iSlabProtect = 20;

	public float fCNCThermDilatation = 1E-05f;

	public float fSteelThermDilatation = 1.2E-05f;

	public float Gparapet = 8.4f;

	public float Gblock = 8.4f;

	public float Gfacing_Int = 0.8f;

	public float Gfacing_Ext = 0.9f;

	public float Gfacing_Bth = 0.9f;

	public bool bReadLinkInfillWall;

	public float GC
	{
		get
		{
			return Gc;
		}
		set
		{
			Gc = value;
		}
	}

	public float FIB
	{
		get
		{
			return FIb;
		}
		set
		{
			FIb = value;
		}
	}

	public float FJB
	{
		get
		{
			return FJb;
		}
		set
		{
			FJb = value;
		}
	}

	public float FIC
	{
		get
		{
			return FIc;
		}
		set
		{
			FIc = value;
		}
	}

	public float FJC
	{
		get
		{
			return FJc;
		}
		set
		{
			FJc = value;
		}
	}

	public float FIW
	{
		get
		{
			return FIw;
		}
		set
		{
			FIw = value;
		}
	}

	public float FJWh
	{
		get
		{
			return FJwh;
		}
		set
		{
			FJwh = value;
		}
	}

	public float SlabSteel
	{
		get
		{
			return fSlabSteel;
		}
		set
		{
			fSlabSteel = value;
		}
	}

	public float WallDensity
	{
		get
		{
			return wallDensity;
		}
		set
		{
			wallDensity = value;
		}
	}

	public float GS
	{
		get
		{
			return Gs;
		}
		set
		{
			Gs = value;
		}
	}

	public sbyte SteelNo
	{
		get
		{
			return chSteelNo;
		}
		set
		{
			chSteelNo = value;
		}
	}

	public sbyte SectionSteelNo
	{
		get
		{
			return chSectionSteelNo;
		}
		set
		{
			chSectionSteelNo = value;
		}
	}

	public float RN
	{
		get
		{
			return Rn;
		}
		set
		{
			Rn = value;
		}
	}

	public short ACa
	{
		get
		{
			return Aca;
		}
		set
		{
			Aca = value;
		}
	}

	public short BCb
	{
		get
		{
			return Bcb;
		}
		set
		{
			Bcb = value;
		}
	}

	public short WallProtect
	{
		get
		{
			return iWallProtect;
		}
		set
		{
			iWallProtect = value;
		}
	}

	public short SlabProtect
	{
		get
		{
			return iSlabProtect;
		}
		set
		{
			iSlabProtect = value;
		}
	}

	public float CNCThermDilatation
	{
		get
		{
			return fCNCThermDilatation;
		}
		set
		{
			fCNCThermDilatation = value;
		}
	}

	public float SteelThermDilatation
	{
		get
		{
			return fSteelThermDilatation;
		}
		set
		{
			fSteelThermDilatation = value;
		}
	}

	public float GParapet
	{
		get
		{
			return Gparapet;
		}
		set
		{
			Gparapet = value;
		}
	}

	public float GBlock
	{
		get
		{
			return Gblock;
		}
		set
		{
			Gblock = value;
		}
	}

	public float GFacing_Int
	{
		get
		{
			return Gfacing_Int;
		}
		set
		{
			Gfacing_Int = value;
		}
	}

	public float GFacing_Ext
	{
		get
		{
			return Gfacing_Ext;
		}
		set
		{
			Gfacing_Ext = value;
		}
	}

	public float GFacing_Bth
	{
		get
		{
			return Gfacing_Bth;
		}
		set
		{
			Gfacing_Bth = value;
		}
	}

	public void RevitToGSCAD()
	{
		CssCadInterface.SetGsSapMaterialInform(ref Gc, ref FIb, ref FJb, ref FIc, ref FJc, ref FIw, ref FJwh, ref fSlabSteel, ref wallDensity, ref Gs, ref chSteelNo, ref chSectionSteelNo, ref Rn, ref Aca, ref Bcb, ref iWallProtect, ref iSlabProtect, ref fCNCThermDilatation, ref fSteelThermDilatation);
	}

	public void GSCADToRevit()
	{
		CssCadInterface.GetGsSapMaterialInform(ref Gc, ref FIb, ref FJb, ref FIc, ref FJc, ref FIw, ref FJwh, ref fSlabSteel, ref wallDensity, ref Gs, ref chSteelNo, ref chSectionSteelNo, ref Rn, ref Aca, ref Bcb, ref iWallProtect, ref iSlabProtect, ref fCNCThermDilatation, ref fSteelThermDilatation);
	}
}
