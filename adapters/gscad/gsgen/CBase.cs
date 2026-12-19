namespace GsRevit;

public class CBase
{
	public float fMux = 10000f;

	public float fMuy = 10000f;

	public float fMuz = 10000f;

	public float fBaseMaxPress = 180f;

	public float fFloorLoad;

	public float fLiveLoadOnTunnelBottom = 6f;

	public float fLiveLoadOnTunnelTop;

	public float fSlabGuardLoad;

	public float fOutWallFloorLoad = 3.5f;

	public float fInnerWallLiveLoad = 4f;

	public float fWallGuardLoad;

	public float fEarthHeight;

	public float fWaterHeight;

	public float fEarthSelfWeight = 18f;

	public float fUnderMaxCrack = 0.2f;

	public sbyte chDefenceClass;

	public int iDefenceFloors;

	public float fRigidtyRatio = 3f;

	public int iWallProtect = 35;

	public float fWeight = 18f;

	public float fOutHeight;

	public float fPressRatio = 0.5f;

	public float fSlabLoad;

	public float fWallLoad;

	public float Mux
	{
		get
		{
			return fMux;
		}
		set
		{
			fMux = value;
		}
	}

	public float Muy
	{
		get
		{
			return fMuy;
		}
		set
		{
			fMuy = value;
		}
	}

	public float Muz
	{
		get
		{
			return fMuz;
		}
		set
		{
			fMuz = value;
		}
	}

	public void RevitToGSCAD()
	{
		CssCadInterface.SetGsSapBaseInform(ref fMux, ref fMuy, ref fMuz);
	}

	public void GSCADToRevit()
	{
		CssCadInterface.GetGsSapBaseInform(ref fMux, ref fMuy, ref fMuz);
	}
}
