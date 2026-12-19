namespace GsRevit;

public class CBrick
{
	public sbyte structtype;

	public sbyte numframe;

	public sbyte framecomp = 1;

	public float splitlevel = 7f;

	public sbyte floorstifftype = 1;

	public float brickweight = 22f;

	public sbyte brickmaterial = 1;

	public sbyte colaffect;

	public float xbltoside = 0.1f;

	public float xbltocol = 0.4f;

	public float beamdis1 = 0.6f;

	public float beamdis2 = 0.8f;

	public sbyte conmortar;

	public float fHollowRat;

	public sbyte Structtype
	{
		get
		{
			return structtype;
		}
		set
		{
			structtype = value;
		}
	}

	public sbyte Numframe
	{
		get
		{
			return numframe;
		}
		set
		{
			numframe = value;
		}
	}

	public sbyte Framecomp
	{
		get
		{
			return framecomp;
		}
		set
		{
			framecomp = value;
		}
	}

	public float Splitlevel
	{
		get
		{
			return splitlevel;
		}
		set
		{
			splitlevel = value;
		}
	}

	public sbyte Floorstifftype
	{
		get
		{
			return floorstifftype;
		}
		set
		{
			floorstifftype = value;
		}
	}

	public float Brickweight
	{
		get
		{
			return brickweight;
		}
		set
		{
			brickweight = value;
		}
	}

	public sbyte Brickmaterial
	{
		get
		{
			return brickmaterial;
		}
		set
		{
			brickmaterial = value;
		}
	}

	public sbyte Colaffect
	{
		get
		{
			return colaffect;
		}
		set
		{
			colaffect = value;
		}
	}

	public float Xbltoside
	{
		get
		{
			return xbltoside;
		}
		set
		{
			xbltoside = value;
		}
	}

	public float Xbltocol
	{
		get
		{
			return xbltocol;
		}
		set
		{
			xbltocol = value;
		}
	}

	public float Beamdis1
	{
		get
		{
			return beamdis1;
		}
		set
		{
			beamdis1 = value;
		}
	}

	public float Beamdis2
	{
		get
		{
			return beamdis2;
		}
		set
		{
			beamdis2 = value;
		}
	}

	public sbyte Conmortar
	{
		get
		{
			return conmortar;
		}
		set
		{
			conmortar = value;
		}
	}

	public float HollowRat
	{
		get
		{
			return fHollowRat;
		}
		set
		{
			fHollowRat = value;
		}
	}

	public void RevitToGSCAD()
	{
		framecomp = 1;
		CssCadInterface.SetGsSapBrickInform(ref structtype, ref numframe, ref framecomp, ref splitlevel, ref floorstifftype, ref brickweight, ref brickmaterial, ref colaffect, ref xbltoside, ref xbltocol, ref beamdis1, ref beamdis2, ref conmortar, ref fHollowRat);
	}

	public void GSCADToRevit()
	{
		CssCadInterface.GetGsSapBrickInform(ref structtype, ref numframe, ref framecomp, ref splitlevel, ref floorstifftype, ref brickweight, ref brickmaterial, ref colaffect, ref xbltoside, ref xbltocol, ref beamdis1, ref beamdis2, ref conmortar, ref fHollowRat);
		framecomp = 1;
	}
}
