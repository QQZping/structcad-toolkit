namespace GsRevit;

public class CGen
{
	public short Nbase;

	public short nfix;

	public short oTransLayerNum;

	public short[] poTransLayerNo = new short[8];

	public sbyte St = 1;

	public sbyte Msme;

	public float Ssaft = 1f;

	public short Mvec = 2;

	public sbyte pdelt = 1;

	public sbyte Mbcm = 1;

	public sbyte Nstc;

	public sbyte chColLength;

	public float fVertDivideLen = 2f;

	public float fHornDivideLen = 2f;

	public sbyte chYXCol;

	public sbyte chAllStiffSlab;

	public short oBuildingInMaxNo;

	public short oWeakNum;

	public short[] oWeakNos = new short[10];

	public sbyte chFillWall;

	public short oEnhanceNum;

	public short[] oEnhanceNos = new short[10];

	public short oAnnexLayerNum;

	public sbyte chSlabAffectBeamReinf = 1;

	public sbyte chPressAffectBeamReinf = 1;

	public sbyte chTallBuilding = 1;

	public sbyte chGDTallBuilding;

	public sbyte chPrecast;

	public sbyte chCompTowers;

	public sbyte chSelfWeight = 1;

	public sbyte chCodeVersion = 4;

	public float fStructToArchH;

	public sbyte chProducerNo;

	public short NBase
	{
		get
		{
			return Nbase;
		}
		set
		{
			Nbase = value;
		}
	}

	public short Nfix
	{
		get
		{
			return nfix;
		}
		set
		{
			nfix = value;
		}
	}

	public short TransLayerNum
	{
		get
		{
			return oTransLayerNum;
		}
		set
		{
			oTransLayerNum = value;
		}
	}

	public short[] TransLayerNo
	{
		get
		{
			return poTransLayerNo;
		}
		set
		{
			poTransLayerNo = value;
		}
	}

	public sbyte ST
	{
		get
		{
			return St;
		}
		set
		{
			St = value;
		}
	}

	public sbyte MSme
	{
		get
		{
			return Msme;
		}
		set
		{
			Msme = value;
		}
	}

	public float SSaft
	{
		get
		{
			return Ssaft;
		}
		set
		{
			Ssaft = value;
		}
	}

	public short MVec
	{
		get
		{
			return Mvec;
		}
		set
		{
			Mvec = value;
		}
	}

	public sbyte Pdelt
	{
		get
		{
			return pdelt;
		}
		set
		{
			pdelt = value;
		}
	}

	public sbyte MBcm
	{
		get
		{
			return Mbcm;
		}
		set
		{
			Mbcm = value;
		}
	}

	public sbyte NStc
	{
		get
		{
			return Nstc;
		}
		set
		{
			Nstc = value;
		}
	}

	public sbyte ColLength
	{
		get
		{
			return chColLength;
		}
		set
		{
			chColLength = value;
		}
	}

	public float VertDivideLen
	{
		get
		{
			return fVertDivideLen;
		}
		set
		{
			fVertDivideLen = value;
		}
	}

	public float HornDivideLen
	{
		get
		{
			return fHornDivideLen;
		}
		set
		{
			fHornDivideLen = value;
		}
	}

	public sbyte YXCol
	{
		get
		{
			return chYXCol;
		}
		set
		{
			chYXCol = value;
		}
	}

	public sbyte AllStiffSlab
	{
		get
		{
			return chAllStiffSlab;
		}
		set
		{
			chAllStiffSlab = value;
		}
	}

	public short BuildingInMaxNo
	{
		get
		{
			return oBuildingInMaxNo;
		}
		set
		{
			oBuildingInMaxNo = value;
		}
	}

	public short WeakNum
	{
		get
		{
			return oWeakNum;
		}
		set
		{
			oWeakNum = value;
		}
	}

	public short[] WeakNos
	{
		get
		{
			return oWeakNos;
		}
		set
		{
			oWeakNos = value;
		}
	}

	public sbyte FillWall
	{
		get
		{
			return chFillWall;
		}
		set
		{
			chFillWall = value;
		}
	}

	public short EnhanceNum
	{
		get
		{
			return oEnhanceNum;
		}
		set
		{
			oEnhanceNum = value;
		}
	}

	public short[] EnhanceNos
	{
		get
		{
			return oEnhanceNos;
		}
		set
		{
			oEnhanceNos = value;
		}
	}

	public short AnnexLayerNum
	{
		get
		{
			return oAnnexLayerNum;
		}
		set
		{
			oAnnexLayerNum = value;
		}
	}

	public sbyte SlabAffectBeamReinf
	{
		get
		{
			return chSlabAffectBeamReinf;
		}
		set
		{
			chSlabAffectBeamReinf = value;
		}
	}

	public sbyte PressAffectBeamReinf
	{
		get
		{
			return chPressAffectBeamReinf;
		}
		set
		{
			chPressAffectBeamReinf = value;
		}
	}

	public sbyte TallBuilding
	{
		get
		{
			return chTallBuilding;
		}
		set
		{
			chTallBuilding = value;
		}
	}

	public sbyte GDTallBuilding
	{
		get
		{
			return chGDTallBuilding;
		}
		set
		{
			chGDTallBuilding = value;
		}
	}

	public sbyte Precast
	{
		get
		{
			return chPrecast;
		}
		set
		{
			chPrecast = value;
		}
	}

	public sbyte CompTowers
	{
		get
		{
			return chCompTowers;
		}
		set
		{
			chCompTowers = value;
		}
	}

	public sbyte SelfWeight
	{
		get
		{
			return chSelfWeight;
		}
		set
		{
			chSelfWeight = value;
		}
	}

	public sbyte CodeVersion
	{
		get
		{
			return chCodeVersion;
		}
		set
		{
			chCodeVersion = value;
		}
	}

	public sbyte ProducerNo
	{
		get
		{
			return chProducerNo;
		}
		set
		{
			chProducerNo = value;
		}
	}

	public void RevitToGSCAD()
	{
		CssCadInterface.SetGsSapGenInform(ref Nbase, ref nfix, ref oTransLayerNum, ref poTransLayerNo[0], ref St, ref Msme, ref Ssaft, ref Mvec, ref pdelt, ref Mbcm, ref Nstc, ref chColLength, ref fVertDivideLen, ref fHornDivideLen, ref chYXCol, ref chAllStiffSlab, ref oBuildingInMaxNo, ref oWeakNum, ref oWeakNos[0], ref chFillWall, ref oEnhanceNum, ref oEnhanceNos[0], ref oAnnexLayerNum, ref chSlabAffectBeamReinf, ref chPressAffectBeamReinf, ref chTallBuilding, ref chGDTallBuilding, ref chPrecast, ref chCompTowers, ref chSelfWeight, ref chCodeVersion);
	}

	public void GSCADToRevit()
	{
		CssCadInterface.GetGsSapGenInform(ref Nbase, ref nfix, ref oTransLayerNum, ref poTransLayerNo[0], ref St, ref Msme, ref Ssaft, ref Mvec, ref pdelt, ref Mbcm, ref Nstc, ref chColLength, ref fVertDivideLen, ref fHornDivideLen, ref chYXCol, ref chAllStiffSlab, ref oBuildingInMaxNo, ref oWeakNum, ref oWeakNos[0], ref chFillWall, ref oEnhanceNum, ref oEnhanceNos[0], ref oAnnexLayerNum, ref chSlabAffectBeamReinf, ref chPressAffectBeamReinf, ref chTallBuilding, ref chGDTallBuilding, ref chPrecast, ref chCompTowers, ref chSelfWeight, ref chCodeVersion);
	}
}
