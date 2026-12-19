using System;
using System.Runtime.InteropServices;
using System.Text;

namespace GsRevit;

public static class CssCadInterface
{
	public struct TGsSectData
	{
		public byte chSectType;

		public sbyte m_chGongYi_X;

		public sbyte m_chGongYi_Y;

		public float B;

		public float H;

		public float U;

		public float T;

		public float D;

		public float F;

		public float U1;

		public float T1;

		public float D1;

		public float F1;
	}

	public struct THrSectData
	{
		public byte chSectType;

		public sbyte m_chGongYi_X;

		public sbyte m_chGongYi_Y;

		public double h;

		public double b;

		public double tw;

		public double t;

		public double r;

		public double r1;

		public double fall;

		public double interval;

		public byte bLong;

		public byte chMirror;

		public unsafe fixed sbyte libName[100];

		public unsafe fixed sbyte sectName[200];

		public double x0;

		public double y0;

		public double area;

		public double Ix0;

		public double Iy0;

		public double Ix0y0;
	}

	public struct TCfSectData
	{
		public byte chSectType;

		public sbyte m_chGongYi_X;

		public sbyte m_chGongYi_Y;

		public double h;

		public double b;

		public double a;

		public double t;

		public double tf;

		public double C;

		public double r;

		public double r1;

		public double It;

		public double Iw;

		public double Iz;

		public double Wx1;

		public double Wx2;

		public double Wy1;

		public double Wy2;

		public byte chMirror;

		public unsafe fixed sbyte libName[100];

		public unsafe fixed sbyte sectName[200];

		public double x0;

		public double y0;

		public double area;

		public double Ix0;

		public double Iy0;

		public double Ix0y0;
	}

	[StructLayout(LayoutKind.Explicit)]
	public struct TBaseSectData
	{
		[FieldOffset(0)]
		public TGsSectData gsSectData;

		[FieldOffset(0)]
		public THrSectData hrSectData;

		[FieldOffset(0)]
		public TCfSectData cfSectData;
	}

	public struct TColumn
	{
		public float x1;

		public float y1;

		public float z1;

		public float x2;

		public float y2;

		public float z2;

		public float fAngle;

		public TBaseSectData sectData;

		public byte chIsBeam;
	}

	public struct TBeam
	{
		public float x1;

		public float y1;

		public float z1;

		public float x2;

		public float y2;

		public float z2;

		public float fAngle;

		public TBaseSectData sectData;
	}

	public struct TArcBeam
	{
		public float fH;

		public float xcenter;

		public float ycenter;

		public float radius;

		public float angle1;

		public float angle2;

		public TBaseSectData sectData;
	}

	public struct TWall
	{
		public float x1;

		public float y1;

		public float z1;

		public float x2;

		public float y2;

		public float z2;

		public float T;

		public float downz1;

		public float downz2;

		private byte chLink1;

		private byte chLink2;
	}

	public struct TBrickWall
	{
		public float x1;

		public float y1;

		public float z1;

		public float x2;

		public float y2;

		public float z2;

		public float T;
	}

	public struct TArcWall
	{
		public float fH;

		public float xcenter;

		public float ycenter;

		public float radius;

		public float angle1;

		public float angle2;

		public float fDownH;

		public float T;
	}

	public struct TSlab
	{
		public int iEdgeNum;

		public float T;

		public unsafe fixed float x[100];

		public unsafe fixed float y[100];

		public unsafe fixed float z[100];
	}

	public struct TLColumn
	{
		public float x;

		public float y;

		public float z;

		public float fAngle;

		public float fDownH;

		public float B;

		public float H;

		public float B1;

		public float H1;

		public float T1;

		public float T2;
	}

	public struct TTColumn
	{
		public float x;

		public float y;

		public float z;

		public float fAngle;

		public float fDownH;

		public float B;

		public float H;

		public float B1;

		public float H1;

		public float T1;

		public float T2;
	}

	public struct TXColumn
	{
		public float x;

		public float y;

		public float z;

		public float fAngle;

		public float fDownH;

		public float B;

		public float H;

		public float B1;

		public float H1;

		public float T1;

		public float T2;
	}

	public struct TLineSeg
	{
		public float x1;

		public float y1;

		public float z1;

		public float x2;

		public float y2;

		public float z2;

		public byte chGJType;

		public float fWidth;

		public float fOffset;
	}

	public struct TArcLine
	{
		public float fH;

		public float xcenter;

		public float ycenter;

		public float radius;

		public float angle1;

		public float angle2;

		public byte chGJType;

		public float fWidth;

		public float fOffset;
	}

	public struct TAxisNo
	{
		public float x1;

		public float y1;

		public float z1;

		public float x2;

		public float y2;

		public float z2;

		public unsafe fixed sbyte pszName[10];
	}

	public struct TLineInterval
	{
		public float x1;

		public float y1;

		public float z1;

		public float x2;

		public float y2;

		public float z2;

		public unsafe fixed sbyte pszLength[10];
	}

	public struct TArcInterval
	{
		public float fH;

		public float xcenter;

		public float ycenter;

		public float radius;

		public float angle1;

		public float angle2;

		public unsafe fixed sbyte pszLength[10];
	}

	public struct TNoFunction
	{
		public double fH;

		public double xcenter;

		public double ycenter;

		public double radius;

		public double angleX;

		public double angleY;

		public double fH1;

		public double xcenter1;

		public double ycenter1;

		public double radius1;

		public double angleX1;

		public double angleY1;

		public double fH2;

		public double xcenter2;

		public double ycenter2;

		public double radius2;

		public double angleX2;

		public double angleY2;

		public double fH3;

		public double xcenter3;

		public double ycenter3;

		public double radius3;

		public double angleX3;

		public double angleY3;

		public double fH4;

		public double xcenter4;

		public double ycenter4;

		public double radius4;

		public double angleX4;

		public double angleY4;

		public double fH5;

		public double xcenter5;

		public double ycenter5;

		public double radius5;

		public double angleX5;

		public double angleY5;

		public double fH6;

		public double xcenter6;

		public double ycenter6;

		public double radius6;

		public double angleX6;

		public double angleY6;

		public double fH7;

		public double xcenter7;

		public double ycenter7;

		public double radius7;

		public double angleX7;

		public double angleY7;

		public double fH8;

		public double xcenter8;

		public double ycenter8;

		public double radius8;

		public double angleX8;

		public double angleY8;

		public double fHA;

		public double xcenterA;

		public double ycenterA;

		public double radiusA;

		public double angleXA;

		public double angleYA;

		public double fHA1;

		public double xcenterA1;

		public double ycenterA1;

		public double radiusA1;

		public double angleXA1;

		public double angleYA1;

		public double fHA2;

		public double xcenterA2;

		public double ycenterA2;

		public double radiusA2;

		public double angleXA2;

		public double angleYA2;

		public double fHA3;

		public double xcenterA3;

		public double ycenterA3;

		public double radiusA3;

		public double angleXA3;

		public double angleYA3;

		public double fHA4;

		public double xcenterA4;

		public double ycenterA4;

		public double radiusA4;

		public double angleXA4;

		public double angleYA4;

		public double fHA5;

		public double xcenterA5;

		public double ycenterA5;

		public double radiusA5;

		public double angleXA5;

		public double angleYA5;

		public double fHA6;

		public double xcenterA6;

		public double ycenterA6;

		public double radiusA6;

		public double angleXA6;

		public double angleYA6;

		public double fHA7;

		public double xcenterA7;

		public double ycenterA7;

		public double radiusA7;

		public double angleXA7;

		public double angleYA7;

		public double fHA8;

		public double xcenterA8;

		public double ycenterA8;

		public double radiusA8;

		public double angleXA8;

		public double angleYA8;

		public double fHB;

		public double xcenterB;

		public double ycenterB;

		public double radiusB;

		public double angleXB;

		public double angleYB;

		public double fHB1;

		public double xcenterB1;

		public double ycenterB1;

		public double radiusB1;

		public double angleXB1;

		public double angleYB1;

		public double fHB2;

		public double xcenterB2;

		public double ycenterB2;

		public double radiusB2;

		public double angleXB2;

		public double angleYB2;

		public double fHB3;

		public double xcenterB3;

		public double ycenterB3;

		public double radiusB3;

		public double angleXB3;

		public double angleYB3;

		public double fHB4;

		public double xcenterB4;

		public double ycenterB4;

		public double radiusB4;

		public double angleXB4;

		public double angleYB4;

		public double fHB5;

		public double xcenterB5;

		public double ycenterB5;

		public double radiusB5;

		public double angleXB5;

		public double angleYB5;

		public double fHB6;

		public double xcenterB6;

		public double ycenterB6;

		public double radiusB6;

		public double angleXB6;

		public double angleYB6;

		public double fHB7;

		public double xcenterB7;

		public double ycenterB7;

		public double radiusB7;

		public double angleXB7;

		public double angleYB7;

		public double fHB8;

		public double xcenterB8;

		public double ycenterB8;

		public double radiusB8;

		public double angleXB8;

		public double angleYB8;
	}

	public struct TEarthMat
	{
		public float x0;

		public float y0;

		public byte numlayer;

		public float thick1;

		public float thick2;

		public float thick3;

		public float thick4;

		public float thick5;

		public float thick6;

		public float thick7;

		public float thick8;

		public float thick9;

		public float thick10;

		public float thick11;

		public float thick12;

		public float thick13;

		public float thick14;

		public float thick15;

		public float Es1;

		public float Es2;

		public float Es3;

		public float Es4;

		public float Es5;

		public float Es6;

		public float Es7;

		public float Es8;

		public float Es9;

		public float Es10;

		public float Es11;

		public float Es12;

		public float Es13;

		public float Es14;

		public float Es15;
	}

	[StructLayout(LayoutKind.Explicit)]
	public struct CGSIOParam
	{
		[FieldOffset(0)]
		public TColumn Column;

		[FieldOffset(0)]
		public TBeam Beam;

		[FieldOffset(0)]
		public TArcBeam ArcBeam;

		[FieldOffset(0)]
		public TWall Wall;

		[FieldOffset(0)]
		public TBrickWall BrickWall;

		[FieldOffset(0)]
		public TArcWall ArcWall;

		[FieldOffset(0)]
		public TSlab Slab;

		[FieldOffset(0)]
		public TLColumn LColumn;

		[FieldOffset(0)]
		public TTColumn TColumn;

		[FieldOffset(0)]
		public TXColumn XColumn;

		[FieldOffset(0)]
		public TLineSeg LineSeg;

		[FieldOffset(0)]
		public TArcLine ArcLine;

		[FieldOffset(0)]
		public TAxisNo AxisNo;

		[FieldOffset(0)]
		public TLineInterval LineInterval;

		[FieldOffset(0)]
		public TArcInterval ArcInterval;

		[FieldOffset(0)]
		public TEarthMat EarthMat;
	}

	public struct SBJM
	{
		public char m_type;

		public float m_fh1;

		public float m_fh2;

		public float m_fh3;

		public float m_fh4;

		public float m_fh5;

		public float m_fh6;

		public float m_fh7;

		public float m_fh8;

		public float m_fa1;

		public float m_fa2;

		public float m_fa3;

		public float m_fa4;

		public float m_fa5;

		public float m_fa6;
	}

	public struct SColHat
	{
		public char m_chHatType;

		public float m_fB1;

		public float m_fH1;

		public float m_fB2;

		public float m_fH2;

		public float m_fH3;

		public float m_fH4;
	}

	public struct TUniForce
	{
		public sbyte chEdgeNo;

		public float fF;
	}

	public struct TConForce
	{
		public sbyte chEdgeNo;

		public float fF;

		public float fL;
	}

	public struct TLocTriForce
	{
		public sbyte chEdgeNo;

		public float fF;

		public float fL1;

		public float fL2;

		public float fL3;
	}

	public struct TLocTrapeForce
	{
		public sbyte chEdgeNo;

		public float fF1;

		public float fF2;

		public float fL1;

		public float fL2;
	}

	public struct TTrapeForce
	{
		public sbyte chEdgeNo;

		public float fF1;

		public float fF2;

		public float fL1;

		public float fL2;
	}

	public struct TUniMoment
	{
		public sbyte chEdgeNo;

		public float fM;
	}

	public struct TConMoment
	{
		public sbyte chEdgeNo;

		public float fM;

		public float fL;
	}

	public struct TPlainUniForce
	{
		public sbyte chPlainNo;

		public float fF;
	}

	public struct TPlainDisForce
	{
		public sbyte chPlainNo;

		public unsafe fixed float fF[4];
	}

	public struct TCubeUniForce
	{
		public float fF;
	}

	public struct TCubeDisForce
	{
		public unsafe fixed float fF[4];
	}

	public struct TPointForce
	{
		public float fF;
	}

	public struct TPointMoment
	{
		public float fM;
	}

	public struct TNodeMassZ
	{
		public float fMassZ;
	}

	public struct TDeltT
	{
		public float fDeltT;
	}

	public struct TGradT
	{
		public float fDeltT;
	}

	public struct TBroken
	{
		public float fP;

		public short oRelativeNum;

		public unsafe float* fRelatives;

		public unsafe float* fOffsets;
	}

	public struct TParabola
	{
		public float fP;

		public short oRelativeNum;

		public float fD;

		public unsafe float* fRelatives;

		public unsafe float* fOffsets;
	}

	public struct TLineWindUni
	{
		public sbyte chEdgeNo;

		public float fTxCoef;

		public float fWidth;
	}

	public struct TPlainWindUni
	{
		public sbyte chPlainNo;

		public float fTxCoef;

		public float fArea;
	}

	public struct TPlainLineUni
	{
		public sbyte chPlainNo;

		public float fF;

		public float fWidth;

		public float x1;

		public float y1;

		public float x2;

		public float y2;
	}

	[StructLayout(LayoutKind.Explicit, Size = 5000)]
	public struct CGSLoadParam
	{
		[FieldOffset(0)]
		public TUniForce UniForce;

		[FieldOffset(0)]
		public TConForce ConForce;

		[FieldOffset(0)]
		public TLocTriForce LocTriForce;

		[FieldOffset(0)]
		public TLocTrapeForce LocTrapeForce;

		[FieldOffset(0)]
		public TTrapeForce TrapeForce;

		[FieldOffset(0)]
		public TUniMoment UniMoment;

		[FieldOffset(0)]
		public TConMoment ConMoment;

		[FieldOffset(0)]
		public TPlainUniForce PlainUniForce;

		[FieldOffset(0)]
		public TPlainDisForce PlainDisForce;

		[FieldOffset(0)]
		public TCubeUniForce CubeUniForce;

		[FieldOffset(0)]
		public TCubeDisForce CubeDisForce;

		[FieldOffset(0)]
		public TPointForce PointForce;

		[FieldOffset(0)]
		public TPointMoment PointMoment;

		[FieldOffset(0)]
		public TNodeMassZ NodeMassZ;

		[FieldOffset(0)]
		public TDeltT DeltT;

		[FieldOffset(0)]
		public TGradT GradT;

		[FieldOffset(0)]
		public TBroken Broken;

		[FieldOffset(0)]
		public TParabola Parabola;

		[FieldOffset(0)]
		public TLineWindUni LineWindUni;

		[FieldOffset(0)]
		public TPlainWindUni PlainWindUni;

		[FieldOffset(0)]
		public TPlainLineUni PlainLineUni;
	}

	public struct TGeneralInfo_Gen
	{
		public short Nbase;

		public short nfix;

		public short oTransLayerNum;

		public unsafe fixed short poTransLayerNo[8];

		public char St;

		public char Msme;

		public float Ssaft;

		public char Mvec;

		public char pdelt;

		public char Mbcm;

		public char Nstc;

		public char chColLength;

		public float fVertDivideLen;

		public float fHornDivideLen;

		public char chYXCol;

		public char chAllStiffSlab;

		public short oBuildingInMaxNo;

		public short oWeakNum;

		public unsafe fixed short oWeakNos[10];

		public char chFillWall;

		public short oEnhanceNum;

		public unsafe fixed short oEnhanceNos[10];

		public short oAnnexLayerNum;

		public char chSlabAffectBeamReinf;

		public char chPressAffectBeamReinf;

		public char chTallBuilding;
	}

	public struct TGeneralInfo_Quake
	{
		public char Mear;

		public float Naf;

		public char Kd;

		public char Ner;

		public float fHornQuakeMaxValue;

		public float fPeriod;

		public float Gss;

		public char numangle;

		public unsafe fixed float angle[8];

		public char chModeMethod;

		public byte Nmode;

		public char TwoEq;

		public char Nf;

		public char Nw;

		public float Tc;

		public float Em;

		public char littleatticnum;

		public unsafe fixed short littleatticfloorNo[15];

		public float Rt1;

		public char px;

		public int iNumVoLayer;

		public unsafe fixed int iVoLayer[10];

		public char chYield;

		public char chQuakeLevel;

		public short iNumWave;

		public unsafe fixed char szWaveName[640];

		public float fPeakAccX;

		public float fPeakAccY;

		public float fPeakAccZ;

		public float fWaveVelocity;

		public char chVertQuake;

		public unsafe fixed float fMassOffsets[8];

		public float fGam;

		public char chDetailQuake;

		public float fMaxV0Mag;

		public float fMaxKzColMag;
	}

	public struct TGeneralInfo_Mod
	{
		public float Blz;

		public float Bk;

		public float Bk800;

		public float Bt;

		public float Bm;

		public float Tb;

		public float fBeamEqMag;

		public char Live;

		public int iMaxArange;

		public float frG;

		public float frWater;

		public float frL;

		public float fwL;

		public float fwLRoof;

		public float fQuakeLiveDis;

		public float frC;

		public float fwC;

		public float frEC;

		public float frT;

		public float fwT;

		public float frS;

		public float fwS;

		public float frW;

		public float fwW;

		public float frEH;

		public float frEV;

		public float fQuasiLive;

		public float fQuasiLiveRoof;

		public float fQuasiCrane;

		public float fQuasiSnow;

		public unsafe fixed float fLiveDiscounts[6];

		public float fLiveMagCoef;
	}

	public struct TGeneralInfo_Material
	{
		public float Gc;

		public float FIb;

		public float FJb;

		public float FIc;

		public float FJc;

		public float FIw;

		public float FJwh;

		public float fSlabSteel;

		public float Gs;

		public char chSteelNo;

		public char chSectionSteelNo;

		public float Rn;

		public int Aca;

		public int Bcb;

		public int iWallProtect;

		public int iSlabProtect;

		public float fCNCThermDilatation;

		public float fSteelThermDilatation;
	}

	public struct TGeneralInfo_Wind
	{
		public char Mwin;

		public unsafe fixed float Mbwl[8];

		public float fHeigh;

		public char Srg;

		public char Ndss;

		public int Hf1;

		public unsafe fixed float Sc1[8];

		public int Hf2;

		public unsafe fixed float Sc2[8];

		public int Hf3;

		public unsafe fixed float Sc3[8];

		public unsafe fixed float fT[8];

		public char numangle;

		public unsafe fixed float angle[8];

		public float Gss;

		public char chCrossWind;

		public float fSt;

		public unsafe fixed float MbwlConfort[8];

		public float GssConfort;

		public float fWindMagCoef;

		public char chStructSectType;

		public unsafe fixed float fbBs[8];

		public char chTortWind;
	}

	public struct TGeneralInfo_Stdfloor
	{
		public unsafe int* geostdfloor;

		public int number;
	}

	public struct TGeneralInfo_High
	{
		public unsafe int* floornum;

		public unsafe float* highness;

		public int number;
	}

	public struct TGeneralInfo_ColConcreteClass
	{
		public unsafe int* floornum;

		public unsafe char* concreteclass;

		public int number;
	}

	public struct TGeneralInfo_BeamConcreteClass
	{
		public unsafe int* floornum;

		public unsafe char* concreteclass;

		public int number;
	}

	public struct TGeneralInfo_SlabConcreteClass
	{
		public unsafe int* floornum;

		public unsafe char* concreteclass;

		public int number;
	}

	public struct TGeneralInfo_Mortar
	{
		public unsafe int* floornum;

		public unsafe float* intensityclass;

		public int number;
	}

	public struct TGeneralInfo_Brick
	{
		public unsafe int* floornum;

		public unsafe float* intensityclass;

		public int number;
	}

	public struct TGeneralInfo_Slant
	{
		public unsafe int* floornum;

		public unsafe float* elasticity;

		public unsafe float* compress;

		public int number;
	}

	public struct TGeneralInfo_Tube
	{
		public unsafe int* floornum;

		public unsafe float* elasticity;

		public unsafe float* compress;

		public unsafe int* tensile;

		public int number;
	}

	public struct TGeneralInfo_Base
	{
		public float fMux;

		public float fMuy;

		public char chDefenceClass;

		public int iDefenceFloors;

		public float fRigidtyRatio;

		public int iWallProtect;

		public float fWeight;

		public float fOutHeight;

		public float fPressRatio;

		public float fWaterHeight;

		public float fFloorLoad;

		public float fSlabLoad;

		public float fWallLoad;
	}

	public struct CGSSapGeneralInfrom
	{
		public int totalfloornum;

		public float x_maxsize;

		public float y_maxsize;

		public float x_minsize;

		public float y_minsize;

		public short oWorkNum;

		public unsafe fixed char szWorkName[600];

		public unsafe fixed char szSimpleWorkName[300];

		public unsafe fixed char chWorkCombType[30];

		public TGeneralInfo_Gen Gen;

		public TGeneralInfo_Quake Quake;

		public TGeneralInfo_Mod Mod;

		public TGeneralInfo_Material Material;

		public TGeneralInfo_Wind Wind;

		public TGeneralInfo_Base Base;

		public TGeneralInfo_Stdfloor Stdfloor;

		public TGeneralInfo_High High;

		public TGeneralInfo_ColConcreteClass ColConcreteClass;

		public TGeneralInfo_BeamConcreteClass BeamConcreteClass;

		public TGeneralInfo_SlabConcreteClass SlabConcreteClass;

		public TGeneralInfo_Mortar Mortar;

		public TGeneralInfo_Brick Brick;

		public TGeneralInfo_Slant Slant;

		public TGeneralInfo_Tube Tube;
	}

	public struct TGsLayerInfo
	{
		public int Stdfloor;

		public int iLowerfloor;

		public float highness;

		public int iTowerID;

		public char ColConcreteClass;

		public char BeamConcreteClass;

		public char SlabConcreteClass;

		public float MortarIntensityclass;

		public float BrickIntensityclass;

		public float SlantElasticity;

		public float Slantcompress;

		public float TubeElasticity;

		public float Tubecompress;

		public float TubeTensile;
	}

	public struct CGSIOParams
	{
		[MarshalAs(UnmanagedType.ByValTStr, SizeConst = 12)]
		public string szName;

		public short oLayerNo;

		public CGSIOParam cGSIOParam;

		public short oLoadNum;
	}

	public struct CGSLoadIOParams
	{
		public CGSLoadParam cGSLoadIOParam;
	}

	public struct CGSIOParamAxisNo
	{
		public float x1;

		public float y1;

		public float z1;

		public float x2;

		public float y2;

		public float z2;

		[MarshalAs(UnmanagedType.ByValTStr, SizeConst = 10)]
		public string pszName;
	}

	[StructLayout(LayoutKind.Sequential, Pack = 1)]
	public struct TCustomMaterialIO
	{
		public float m_fElasticity;

		public float m_fPossion;
	}

	[StructLayout(LayoutKind.Sequential, Pack = 1)]
	public struct TSteelIO
	{
		public unsafe fixed sbyte m_szMark[10];

		public float m_fNetSectionScale;
	}

	[StructLayout(LayoutKind.Sequential, Pack = 1)]
	public struct TConcreteIO
	{
		public float m_chConcreteClass;

		public float m_fMainSteel;

		public float m_fHoopSteel;

		public float m_fProtectThick;
	}

	[StructLayout(LayoutKind.Sequential, Pack = 1)]
	public struct TSteelConcreteIO
	{
		public float m_fRou_Steel;

		public float m_fThermalDilatation_Steel;

		public unsafe fixed sbyte m_szMark[10];

		public float m_fNetSectionScale;

		public float m_fRou_Concrete;

		public float m_fThermalDilatation_Concrete;

		public float m_chConcreteClass;

		public float m_fMainSteel;

		public float m_fHoopSteel;

		public float m_fProtectThick;
	}

	[StructLayout(LayoutKind.Sequential, Pack = 1)]
	public struct TBrickIO
	{
		public sbyte m_chBrickType;

		public float m_fBrickClass;

		public float m_fMortarClass;

		public float m_fHollowRat;
	}

	[StructLayout(LayoutKind.Explicit, Pack = 1)]
	public struct CMaterialIOParam
	{
		[FieldOffset(0)]
		public sbyte m_type;

		[FieldOffset(1)]
		public float m_fRou;

		[FieldOffset(5)]
		public float m_fThermalDilatation;

		[FieldOffset(9)]
		public TCustomMaterialIO Custom;

		[FieldOffset(9)]
		public TSteelIO Steel;

		[FieldOffset(9)]
		public TConcreteIO Concrete;

		[FieldOffset(9)]
		public TSteelConcreteIO SteelConcrete;

		[FieldOffset(9)]
		public TBrickIO Brick;
	}

	public struct CGSHColBottomHingLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public unsafe fixed sbyte m_sBottomSlabMatName[64];

		public unsafe fixed sbyte m_sAntiShearMatName[64];

		public unsafe fixed sbyte m_sAnchorBoltMatName[64];

		public sbyte m_chHingAnchorBoltDiam;

		public int m_iAnchorBoltNum;

		public unsafe fixed sbyte m_sAnchorBoltType[64];

		public sbyte m_bAnchorBoltAntiShear;

		public sbyte m_chConcrete;

		public float m_fBottomSlabB;

		public float m_fBottomSlabH;

		public float m_fBottomSlabT;

		public unsafe fixed sbyte m_sAntiShearSectLibName[64];

		public unsafe fixed sbyte m_sAntiShearSectName[64];

		public float m_fAntiShearLength;

		public unsafe fixed sbyte m_sColumnSectLibName[64];

		public unsafe fixed sbyte m_sColumnSectName[64];

		public unsafe fixed float m_fAnchorRowInterval[5];

		public unsafe fixed float m_fAnchorColumnInterval[5];

		public unsafe fixed float m_fReinSlabInfo[5];
	}

	public struct CGSHColBottomFixLink
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public unsafe fixed sbyte m_sBottomSlabMatName[64];

		public unsafe fixed sbyte m_sAntiShearMatName[64];

		public unsafe fixed sbyte m_sAnchorBoltMatName[64];

		public int m_iAnchorBoltNum;

		public unsafe fixed sbyte m_sAnchorBoltType[64];

		public sbyte m_chFixAnchorBoltdiam;

		public sbyte m_bAnchorBoltAntiShear;

		public sbyte m_chConcrete;

		public float m_fBottomSlabB;

		public float m_fBottomSlabH;

		public float m_fBottomSlabT;

		public unsafe fixed sbyte m_sAntiShearSectLibName[64];

		public unsafe fixed sbyte m_sAntiShearSectName[64];

		public float m_fAntiShearLength;

		public unsafe fixed sbyte m_sColumnSectLibName[64];

		public unsafe fixed sbyte m_sColumnSectName[64];

		public unsafe fixed float m_fAnchorRowInterval[5];

		public unsafe fixed float m_fAnchorColumnInterval[5];

		public unsafe fixed float m_fReinSlabInfo_a[5];

		public unsafe fixed float m_fReinSlabInfo_b[5];
	}

	public struct CGSGJEdgeColFixVertLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public unsafe fixed sbyte m_sReinSlabMatName[64];

		public unsafe fixed sbyte m_sTopSlabMatName[64];

		public unsafe fixed sbyte m_sEndSlabMatName[64];

		public unsafe fixed sbyte m_sTriangleSlabMatName[64];

		public unsafe fixed sbyte m_sBeamMatName[64];

		public float m_fColB;

		public float m_fColHi;

		public float m_fColHj;

		public float m_fColTw;

		public float m_fColT;

		public float m_fBeamB;

		public float m_fBeamHi;

		public float m_fBeamHj;

		public float m_fBeamLen;

		public float m_fBeamTw;

		public float m_fBeamT;

		public float m_fBeamAngle;

		public float m_fBeamDownAngle;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltRowEndInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fEndSlabB;

		public float m_fEndSlabT;

		public float m_fEndSlabOutLen;

		public float m_fEndSlabInnerLen;

		public float m_fReinSlabLen;

		public float m_fReinSlabThick;

		public sbyte m_bSingleReinSlab;

		public sbyte m_bDoubleReinSlab;

		public sbyte m_bBoltAxisPos;

		public float m_fAntiSlideCoef;

		public unsafe fixed sbyte m_sSurfaceProcessMethod[64];

		public unsafe fixed sbyte m_sColumnSectLibName[64];

		public unsafe fixed sbyte m_sColumnSectName[64];

		public float m_fColCutLen;

		public float m_fTopSlabT;

		public float m_fTopSlabOutLen;

		public float m_fSlantReinSlabOffset;

		public float m_fReinSlabDistToBeam;

		public float m_fTriangleSlabH;

		public float m_fTriangleSlabB;

		public float m_fTriangleSlabT;

		public float m_fInnerCorssBeamH;

		public float m_fInnerCrossColH;

		public float m_fBeamH;
	}

	public struct CGSGJEdgeColFixHornLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public unsafe fixed sbyte m_sReinSlabMatName[64];

		public unsafe fixed sbyte m_sTopSlabMatName[64];

		public unsafe fixed sbyte m_sEndSlabMatName[64];

		public unsafe fixed sbyte m_sTriangleSlabMatName[64];

		public unsafe fixed sbyte m_sBeamMatName[64];

		public float m_fColB;

		public float m_fColHi;

		public float m_fColHj;

		public float m_fColTw;

		public float m_fColT;

		public float m_fBeamB;

		public float m_fBeamHi;

		public float m_fBeamHj;

		public float m_fBeamLen;

		public float m_fBeamTw;

		public float m_fBeamT;

		public float m_fBeamAngle;

		public float m_fBeamDownAngle;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltRowEndInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fEndSlabB;

		public float m_fEndSlabT;

		public float m_fEndSlabOutLen;

		public float m_fEndSlabInnerLen;

		public float m_fReinSlabLen;

		public float m_fReinSlabThick;

		public sbyte m_bSingleReinSlab;

		public sbyte m_bDoubleReinSlab;

		public sbyte m_bBoltAxisPos;

		public float m_fAntiSlideCoef;

		public unsafe fixed sbyte m_sSurfaceProcessMethod[64];

		public unsafe fixed sbyte m_sColumnSectLibName[64];

		public unsafe fixed sbyte m_sColumnSectName[64];

		public float m_fTopSlabT;

		public float m_fReinSlabDistToCol;

		public float m_fTriangleSlabH;

		public float m_fTriangleSlabB;

		public float m_fTriangleSlabT;

		public float m_fInnerCorssBeamH;

		public float m_fInnerCrossColH;

		public float m_fBeamCutLen;
	}

	public struct CGSGJEdgeColFixSlantLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public unsafe fixed sbyte m_sReinSlabMatName[64];

		public unsafe fixed sbyte m_sTopSlabMatName[64];

		public unsafe fixed sbyte m_sEndSlabMatName[64];

		public unsafe fixed sbyte m_sTriangleSlabMatName[64];

		public unsafe fixed sbyte m_sBeamMatName[64];

		public float m_fColB;

		public float m_fColHi;

		public float m_fColHj;

		public float m_fColTw;

		public float m_fColT;

		public float m_fBeamB;

		public float m_fBeamHi;

		public float m_fBeamHj;

		public float m_fBeamLen;

		public float m_fBeamTw;

		public float m_fBeamT;

		public float m_fBeamAngle;

		public float m_fBeamDownAngle;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltRowEndInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fEndSlabB;

		public float m_fEndSlabT;

		public float m_fEndSlabOutLen;

		public float m_fEndSlabInnerLen;

		public float m_fReinSlabLen;

		public float m_fReinSlabThick;

		public sbyte m_bSingleReinSlab;

		public sbyte m_bDoubleReinSlab;

		public sbyte m_bBoltAxisPos;

		public float m_fAntiSlideCoef;

		public unsafe fixed sbyte m_sSurfaceProcessMethod[64];

		public unsafe fixed sbyte m_sColumnSectLibName[64];

		public unsafe fixed sbyte m_sColumnSectName[64];

		public float m_fReinSlabDist;

		public float m_fInnerCorssBeamH0;

		public float m_fInnerCorssBeamH;

		public float m_fInnerCrossColH;

		public float m_fUpTriangleSlabB;

		public float m_fUpTriangleSlabT;

		public float m_fDownTriangleSlabB;

		public float m_fDownTriangleSlabT;
	}

	public struct CGSGJMidColFixLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public unsafe fixed sbyte m_sReinSlabMatName[64];

		public unsafe fixed sbyte m_sTopSlabMatName[64];

		public unsafe fixed sbyte m_sEndSlabMatName[64];

		public unsafe fixed sbyte m_sTriangleSlabMatName[64];

		public unsafe fixed sbyte m_sBeamMatName[64];

		public float m_fColB;

		public float m_fColH;

		public float m_fColTw;

		public float m_fColT;

		public float m_fBeamH;

		public float m_fBeamT;

		public float m_fBeamAngle;

		public float m_fBeamB;

		public float m_fBeamTw;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltRowEndInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fEndSlabB;

		public float m_fEndSlabT;

		public float m_fEndSlabUpLen;

		public float m_fEndSlabDownLen;

		public float m_fColEndSlabLen;

		public float m_fColumnEndSlabLen;

		public float m_fBeamEndSlabLen;

		public float m_fTopSlabT;

		public float m_fTopSlabOffset;

		public float m_fBeamReinSlabLen;

		public float m_fReinSlabDistToBeam;

		public float m_fReinSlabThick;

		public float m_fBeamReinSlabThick;

		public float m_fBeamReinSlabB;

		public float m_fTriangleSlabH;

		public float m_fTriangleSlabB;

		public float m_fTriangleSlabT;

		public float m_fTriangleUpAngle;

		public float m_fTriangleDownAngle;

		public float m_h1;

		public float m_h2;

		public sbyte m_bAllCasesCompSuccess;

		public sbyte m_bAtTop;

		public sbyte m_bSingleReinSlab;

		public sbyte m_bDoubleReinSlab;

		public sbyte m_bBoltAxisPos;

		public unsafe fixed sbyte m_sSurfaceProcessMethod[64];

		public float m_fAntiSlideCoef;

		public unsafe fixed sbyte m_sColumnSectLibName[64];

		public unsafe fixed sbyte m_sColumnSectName[64];
	}

	public struct CGSGJMidColHingLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;
	}

	public struct CGSGJWindColHingLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public unsafe fixed sbyte m_sReinSlabMatName[64];

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public float m_fColH;

		public float m_fColTw;

		public float m_fColT;

		public float m_fTarperedBeamLength;

		public float m_fBeamAngle;

		public float m_fBeamH2;

		public float m_fBeamTW;

		public float m_fBeamT;

		public float m_fBeamH;

		public float m_fBeamB;

		public float m_fBeamDownAngle;

		public float m_fDisFromLinkToBeam;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltRowEndInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fLinkSlabLength;

		public float m_fLinkSlabWidth;

		public float m_fLinkSlabThick;

		public float m_fReinSlabThick;

		public float m_fReinSlabCut;

		public float m_fHoleLength;

		public float m_fHoleWidth;

		public float m_fUpSpringSlabThick;

		public float m_fUpSpringSlabDisToEnd;

		public float m_fUpSpringSlabLength;

		public float m_fDownSpringSlabThick;

		public float m_fDownSpringSlabDisToEnd;

		public float m_fDownSpringSlabLength;

		public float m_fSlantingSpringSlabThick;

		public float m_fSpringSlabHi;

		public float m_fSpringSlabHj;

		public float m_fColTopSlabL;

		public float m_fColTopSlabB;

		public float m_fColTopSlabT;
	}

	public struct CGSGJBeamBeamFixLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public unsafe fixed sbyte m_sReinSlabMatName[64];

		public unsafe fixed sbyte m_sEndSlabMatName[64];

		public unsafe fixed sbyte m_sTriangleSlabMatName[64];

		public unsafe fixed sbyte m_sBeamMatName[64];

		public float m_fBeamB;

		public float m_fBeamH;

		public float m_fBeamTw;

		public float m_fBeamT;

		public float m_fBeamAngle;

		public float m_fBeamDownAngle;

		public float m_fBeamDownAngle2;

		public float m_fBeamH1;

		public float m_fBeamH2;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltRowEndInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fEndSlabB;

		public float m_fEndSlabT;

		public float m_fEndSlabOutLen;

		public float m_fEndSlabInnerLen;

		public float m_fReinSlabLen;

		public float m_fReinSlabThick;

		public float m_fReinSlabDistToBeam;

		public float m_fTriangleSlabH;

		public float m_fTriangleSlabB;

		public float m_fTriangleSlabT;

		public float m_fTriangleSlabUpAngle;

		public sbyte m_bSingleReinSlab;

		public sbyte m_bDoubleReinSlab;

		public sbyte m_bBoltAxisPos;

		public float m_fAntiSlideCoef;

		public unsafe fixed sbyte m_sSurfaceProcessMethod[64];

		public sbyte m_bAllCasesCompSuccess;
	}

	public struct CGSPMHJTrapeSupportLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public int m_iFilletIntensity;

		public float m_fNodeSlabThick;

		public unsafe fixed sbyte m_psBarSectName0[10];

		public unsafe fixed sbyte m_psBarSectName1[10];

		public unsafe fixed sbyte m_psBarSectName2[10];

		public unsafe fixed sbyte m_psBarSectName3[10];

		public unsafe fixed sbyte m_psBarSectName4[10];

		public unsafe fixed sbyte m_psBarSectName5[10];

		public unsafe fixed sbyte m_psBarSectName6[10];

		public unsafe fixed sbyte m_psBarSectName7[10];

		public unsafe fixed sbyte m_psBarSectName8[10];

		public unsafe fixed sbyte m_psBarSectName9[10];

		public unsafe fixed float m_pfLimbBackHeight[10];

		public unsafe fixed float m_pfLimbBackLen[10];

		public unsafe fixed float m_pfLimbTipHeight[10];

		public unsafe fixed float m_pfLimbTipLen[10];

		public float m_fNodeSlabWide;

		public float m_fNodeSlabHeight;

		public float m_fBottomSlabBottomToCenterHeight;

		public float m_fNodeSlabCutWide;

		public float m_fNodeSlabCutLen;

		public float m_fBottomSlabLen;

		public float m_fBottomSlabWide;

		public float m_fBottomSlabThick;

		public float m_fVertEndSlabLen;

		public float m_fVertEndSlabWide;

		public float m_fVertEndSlabThick;

		public float m_fVertReinSlabHeight;

		public float m_fVertReinSlabThick;

		public float m_fVertReinSlabUpCutWide;

		public float m_fVertReinSlabUpCutHeight;

		public float m_fVertReinSlabDownCutWide;

		public float m_fHornReinSlabWide;

		public float m_fHornReinSlabThick;

		public sbyte m_chBoltDiam;

		public sbyte m_chBoltHoleDiam;

		public int m_iBoltInterval;

		public int m_iBoltOffset;
	}

	public struct CGSPMHJTriangleSupportLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public int m_iFilletIntensity;

		public float m_fNodeSlabThick;

		public unsafe fixed sbyte m_psBarSectName0[10];

		public unsafe fixed sbyte m_psBarSectName1[10];

		public unsafe fixed sbyte m_psBarSectName2[10];

		public unsafe fixed sbyte m_psBarSectName3[10];

		public unsafe fixed sbyte m_psBarSectName4[10];

		public unsafe fixed sbyte m_psBarSectName5[10];

		public unsafe fixed sbyte m_psBarSectName6[10];

		public unsafe fixed sbyte m_psBarSectName7[10];

		public unsafe fixed sbyte m_psBarSectName8[10];

		public unsafe fixed sbyte m_psBarSectName9[10];

		public unsafe fixed float m_pfLimbBackHeight[10];

		public unsafe fixed float m_pfLimbBackLen[10];

		public unsafe fixed float m_pfLimbTipHeight[10];

		public unsafe fixed float m_pfLimbTipLen[10];

		public float m_fNodeSlabWide;

		public float m_fNodeSlabLen;

		public float m_fBottomSlabBottomToCenterHeight;

		public float m_fNodeSlabAngle;

		public float m_fBottomSlabLen;

		public float m_fBottomSlabWide;

		public float m_fBottomSlabThick;

		public float m_fReinSlabHeight;

		public float m_fReinSlabThick;

		public float m_fReinSlabUpCutWide;

		public float m_fReinSlabUpCutHeight;

		public float m_fReinSlabInnerCutWide;

		public sbyte m_chBoltDiam;

		public sbyte m_chBoltHoleDiam;

		public int m_iBoltInterval;

		public int m_iBoltOffset;
	}

	public struct CGSPMHJTrustSupportLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public int m_iFilletIntensity;

		public float m_fNodeSlabThick;

		public unsafe fixed sbyte m_psBarSectName0[10];

		public unsafe fixed sbyte m_psBarSectName1[10];

		public unsafe fixed sbyte m_psBarSectName2[10];

		public unsafe fixed sbyte m_psBarSectName3[10];

		public unsafe fixed sbyte m_psBarSectName4[10];

		public unsafe fixed sbyte m_psBarSectName5[10];

		public unsafe fixed sbyte m_psBarSectName6[10];

		public unsafe fixed sbyte m_psBarSectName7[10];

		public unsafe fixed sbyte m_psBarSectName8[10];

		public unsafe fixed sbyte m_psBarSectName9[10];

		public unsafe fixed float m_pfLimbBackHeight[10];

		public unsafe fixed float m_pfLimbBackLen[10];

		public unsafe fixed float m_pfLimbTipHeight[10];

		public unsafe fixed float m_pfLimbTipLen[10];

		public float m_fNodeSlabWide;

		public float m_fNodeSlabLen;

		public float m_fNodeSlabHeight;

		public float m_fBottomSlabBottomToCenterHeight;

		public float m_fNodeSlabAngle;

		public float m_fBottomSlabLen;

		public float m_fBottomSlabWide;

		public float m_fBottomSlabThick;

		public float m_fReinSlabThick;

		public float m_fReinSlabUpCutWide;

		public float m_fReinSlabUpCutHeight;

		public float m_fReinSlabInnerCutWide;

		public float m_fReinSlabInnerCutHeight;

		public sbyte m_chBoltDiam;

		public sbyte m_chBoltHoleDiam;

		public int m_iBoltInterval;

		public int m_iBoltOffset;
	}

	public struct CGSPMHJMidLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public int m_iFilletIntensity;

		public float m_fNodeSlabThick;

		public unsafe fixed sbyte m_psBarSectName0[10];

		public unsafe fixed sbyte m_psBarSectName1[10];

		public unsafe fixed sbyte m_psBarSectName2[10];

		public unsafe fixed sbyte m_psBarSectName3[10];

		public unsafe fixed sbyte m_psBarSectName4[10];

		public unsafe fixed sbyte m_psBarSectName5[10];

		public unsafe fixed sbyte m_psBarSectName6[10];

		public unsafe fixed sbyte m_psBarSectName7[10];

		public unsafe fixed sbyte m_psBarSectName8[10];

		public unsafe fixed sbyte m_psBarSectName9[10];

		public unsafe fixed float m_pfLimbBackHeight[10];

		public unsafe fixed float m_pfLimbBackLen[10];

		public unsafe fixed float m_pfLimbTipHeight[10];

		public unsafe fixed float m_pfLimbTipLen[10];

		public float m_fNodeSlabLeftWide;

		public float m_fNodeSlabRightWide;

		public float m_fNodeSlabUpHeight;

		public float m_fNodeSlabDownHeight;

		public float m_fNodeSlabLeftAngle;

		public float m_fNodeSlabRightAngle;

		public float m_fNodeSlabDipAngle;
	}

	public struct CGSPMHJTopEndLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public int m_iFilletIntensity;

		public float m_fNodeSlabThick;

		public unsafe fixed sbyte m_psBarSectName0[10];

		public unsafe fixed sbyte m_psBarSectName1[10];

		public unsafe fixed sbyte m_psBarSectName2[10];

		public unsafe fixed sbyte m_psBarSectName3[10];

		public unsafe fixed sbyte m_psBarSectName4[10];

		public unsafe fixed sbyte m_psBarSectName5[10];

		public unsafe fixed sbyte m_psBarSectName6[10];

		public unsafe fixed sbyte m_psBarSectName7[10];

		public unsafe fixed sbyte m_psBarSectName8[10];

		public unsafe fixed sbyte m_psBarSectName9[10];

		public unsafe fixed float m_pfLimbBackHeight[10];

		public unsafe fixed float m_pfLimbBackLen[10];

		public unsafe fixed float m_pfLimbTipHeight[10];

		public unsafe fixed float m_pfLimbTipLen[10];

		public float m_fNodeSlabLeftWide;

		public float m_fNodeSlabRightWide;

		public float m_fNodeSlabUpHeight;

		public float m_fNodeSlabDownHeight;

		public float m_fNodeSlabLeftUpAngle;

		public float m_fNodeSlabLeftDownAngle;
	}

	public struct CGSPMHJBottomEndLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public int m_iFilletIntensity;

		public float m_fNodeSlabThick;

		public unsafe fixed sbyte m_psBarSectName0[10];

		public unsafe fixed sbyte m_psBarSectName1[10];

		public unsafe fixed sbyte m_psBarSectName2[10];

		public unsafe fixed sbyte m_psBarSectName3[10];

		public unsafe fixed sbyte m_psBarSectName4[10];

		public unsafe fixed sbyte m_psBarSectName5[10];

		public unsafe fixed sbyte m_psBarSectName6[10];

		public unsafe fixed sbyte m_psBarSectName7[10];

		public unsafe fixed sbyte m_psBarSectName8[10];

		public unsafe fixed sbyte m_psBarSectName9[10];

		public unsafe fixed float m_pfLimbBackHeight[10];

		public unsafe fixed float m_pfLimbBackLen[10];

		public unsafe fixed float m_pfLimbTipHeight[10];

		public unsafe fixed float m_pfLimbTipLen[10];

		public float m_fNodeSlabLeftLen;

		public float m_fNodeSlabRightLen;

		public float m_fNodeSlabUpHeight;

		public float m_fNodeSlabDownHeight;

		public float m_fNodeSlabLeftTopAngle;

		public float m_fNodeSlabRightTopAngle;

		public float m_fNodeSlabLeftAngle;

		public float m_fNodeSlabRightAngle;
	}

	public struct CGSPMHJTopLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public int m_iFilletIntensity;

		public float m_fNodeSlabThick;

		public unsafe fixed sbyte m_psBarSectName0[10];

		public unsafe fixed sbyte m_psBarSectName1[10];

		public unsafe fixed sbyte m_psBarSectName2[10];

		public unsafe fixed sbyte m_psBarSectName3[10];

		public unsafe fixed sbyte m_psBarSectName4[10];

		public unsafe fixed sbyte m_psBarSectName5[10];

		public unsafe fixed sbyte m_psBarSectName6[10];

		public unsafe fixed sbyte m_psBarSectName7[10];

		public unsafe fixed sbyte m_psBarSectName8[10];

		public unsafe fixed sbyte m_psBarSectName9[10];

		public unsafe fixed float m_pfLimbBackHeight[10];

		public unsafe fixed float m_pfLimbBackLen[10];

		public unsafe fixed float m_pfLimbTipHeight[10];

		public unsafe fixed float m_pfLimbTipLen[10];

		public float m_fNodeSlabLeftLen;

		public float m_fNodeSlabRightLen;

		public float m_fNodeSlabUpHeight;

		public float m_fNodeSlabDownHeight;

		public float m_fNodeSlabLeftTopAngle;

		public float m_fNodeSlabRightTopAngle;

		public float m_fNodeSlabLeftAngle;

		public float m_fNodeSlabRightAngle;

		public float m_fCornerSteelLen;

		public unsafe fixed sbyte m_sCornerSteelSectLibName[64];

		public unsafe fixed sbyte m_sCornerSteelSectName[64];

		public float m_fCornerSteelLimbTipLen;

		public float m_fCornerSteelLimbTipThick;

		public float m_fCornerSteelLimbBackLen;

		public float m_fCornerSteelLimbBackThick;

		public float m_fCornerSteelGap;
	}

	public struct CGSPMHJBottomMidLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public int m_iFilletIntensity;

		public float m_fNodeSlabThick;

		public unsafe fixed sbyte m_psBarSectName0[10];

		public unsafe fixed sbyte m_psBarSectName1[10];

		public unsafe fixed sbyte m_psBarSectName2[10];

		public unsafe fixed sbyte m_psBarSectName3[10];

		public unsafe fixed sbyte m_psBarSectName4[10];

		public unsafe fixed sbyte m_psBarSectName5[10];

		public unsafe fixed sbyte m_psBarSectName6[10];

		public unsafe fixed sbyte m_psBarSectName7[10];

		public unsafe fixed sbyte m_psBarSectName8[10];

		public unsafe fixed sbyte m_psBarSectName9[10];

		public unsafe fixed float m_pfLimbBackHeight[10];

		public unsafe fixed float m_pfLimbBackLen[10];

		public unsafe fixed float m_pfLimbTipHeight[10];

		public unsafe fixed float m_pfLimbTipLen[10];

		public float m_fNodeSlabLeftWide;

		public float m_fNodeSlabRightWide;

		public float m_fNodeSlabUpHeight;

		public float m_fNodeSlabDownHeight;

		public float m_fCornerSteelLen;

		public unsafe fixed sbyte m_sCornerSteelSectLibName[64];

		public unsafe fixed sbyte m_sCornerSteelSectName[64];

		public float m_fCornerSteelLimbTipLen;

		public float m_fCornerSteelLimbTipThick;

		public float m_fCornerSteelLimbBackLen;

		public float m_fCornerSteelLimbBackThick;

		public float m_fCornerSteelGap;
	}

	public struct TBoltBallParam
	{
		public int iNo;

		public unsafe fixed sbyte sName[64];

		public float fDiameter;

		public float fCutting;

		public sbyte chCheck;
	}

	public struct TBoltParam
	{
		public int iNo;

		public unsafe fixed sbyte sName[64];

		public float fd0;

		public float fArea;

		public float fd;

		public float fS;

		public float fD;

		public float fL;

		public float fL1;

		public float fM1;

		public float fl;

		public sbyte chCheck;
	}

	public struct TFbParam
	{
		public int iNo;

		public unsafe fixed sbyte sName[64];

		public float fDiameter;

		public float fThick;

		public int iBolt;

		public float fD1;

		public float fD2;

		public float fB;

		public float fE;

		public float fL0;

		public float fWeight;
	}

	public struct TConeParam
	{
		public int iNo;

		public unsafe fixed sbyte sName[64];

		public float fDiameter;

		public float fThick;

		public int iBolt;

		public float fD1;

		public float fD2;

		public float fD3;

		public float fd;

		public float fL1;

		public float fL;

		public float fB;

		public float fL0;

		public float fS;

		public float fWeight;
	}

	public struct TWeldBallParam
	{
		public int iNo;

		public unsafe fixed sbyte sName[64];

		public float fDiameter;

		public float fThick;

		public sbyte chCheck;
	}

	public struct TIntubeParam
	{
		public int iNo;

		public unsafe fixed sbyte sName[64];

		public float fTubeDiameter;

		public float fTubeThick;

		public float fB1;

		public float fL;

		public float ft1;

		public float fWeldOff;
	}

	public struct TEndPartParam
	{
		public float fBarSectDiameter;

		public float fBarSectThick;

		public float fBarDirX;

		public float fBarDirY;

		public float fBarDirZ;

		public TBoltParam pBolt;

		public TFbParam pFb;

		public TConeParam pCone;

		public TIntubeParam pIntube;
	}

	public struct CGSWJWQSphereLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sName[64];

		public unsafe fixed sbyte m_sMatName[64];

		public float m_fDiameter;

		public float m_fThick;

		public float m_fCutting;

		public sbyte m_reinSlabType;

		public float m_fReinSlabThick;

		public float m_fRadiusOfReinSlab;

		public float m_fWIntervalOfReinSlab;
	}

	public struct CGSWJWQSupportLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public float m_fL;

		public float m_fB;

		public float m_ft1;

		public float m_fh;

		public float m_ft2;

		public float m_fCrossSlabAngle;

		public float m_ft3;

		public float m_fH;

		public float m_fD;

		public float m_fhf1;

		public float m_fhf2;

		public float m_fhf3;

		public float m_fhf4;

		public unsafe fixed sbyte m_sSteelNo[64];

		public unsafe fixed sbyte m_sConcreteNo[64];

		public unsafe fixed sbyte m_sBoltNo[64];

		public unsafe fixed sbyte m_sBoltBarNo[64];

		public unsafe fixed sbyte m_sWeldBarNo[64];

		public float m_ft;

		public float m_fPadLen;

		public float m_iBoltDiameter;

		public float m_fa1;

		public float m_fb1;

		public float m_fBb;

		public float m_fBL;

		public float m_ft4;

		public float m_fc1;

		public float m_fc2;

		public int m_ixn;

		public int m_iyn;

		public float m_fBoltBarDiameter;

		public float m_fBoltBarFixLen;

		public float m_fRL;

		public float m_fRB;

		public float m_fRubberThick;

		public float m_ftRs;

		public float m_ftRi;

		public float m_fSideRubberThick;

		public float m_ftSi;

		public int m_ins;

		public float m_fSH;

		public float m_fThetaMax;

		public float m_fRg;
	}

	public struct CGSKJBeamColHHBFixLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public float m_fColH;

		public float m_fColTw;

		public float m_fColB;

		public float m_fColT;

		public float m_fBeamH;

		public float m_fBeamTw;

		public float m_fBeamB;

		public float m_fBeamT;

		public float m_fBeamOffset;

		public float m_fBeamFlangeGrooveX;

		public float m_fBeamFlangeGrooveY;

		public float m_fBeamFlangeGrooveAngle;

		public float m_fTapOfBeamWebSlabToColFlange;

		public float m_fTapOfBeamWebSlabToXbBeam;

		public float m_fWeldingHoleRadius;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltRowMidInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fBoltColumnEndInterval;

		public unsafe fixed sbyte m_sColReinSlabMatName[64];

		public sbyte m_chColReinSlabType;

		public float m_fColReinSlabLength;

		public float m_fColReinSlabWidth;

		public float m_fColReinSlabThick;

		public float m_fColReinSlabCutting;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public sbyte m_chLinkSlabType;

		public float m_fLinkSlabLength;

		public float m_fLinkSlabHeight;

		public float m_fLinkSlabThick;

		public float m_fDistLinkSlabToBeam;

		public unsafe fixed sbyte m_sPadSlabMatName[64];

		public sbyte m_chPadSlabType;

		public float m_fPadSlabLength;

		public float m_fPadSlabWidth;

		public float m_fPadSlabThick;

		public float m_fPadSlabOffset;

		public unsafe fixed sbyte m_sXBBeamWebSlabMatName[64];

		public unsafe fixed sbyte m_sXBBeamFlangeMatName[64];

		public float m_fXBBeamLength;

		public float m_fXBBeamHw;

		public float m_fXBBeamTw;

		public float m_fXBBeamB1;

		public float m_fXBBeamB2;

		public float m_fXBBeamT;
	}

	public struct CGSKJBeamColHHHFixLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public float m_fColH;

		public float m_fColTw;

		public float m_fColB;

		public float m_fColT;

		public float m_fBeamH;

		public float m_fBeamTw;

		public float m_fBeamB;

		public float m_fBeamT;

		public float m_fTapOfBeamToXBBeamFlange;

		public float m_fWeldingHoleRadius;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltRowMidInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fBoltColumnEndInterval;

		public unsafe fixed sbyte m_sColReinSlabMatName[64];

		public sbyte m_chColReinSlabType;

		public float m_fColReinSlabLength;

		public float m_fColReinSlabWidth;

		public float m_fColReinSlabThick;

		public float m_fColReinSlabCutting;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public sbyte m_chLinkSlabType;

		public float m_fLinkSlabLength;

		public float m_fLinkSlabHeight;

		public float m_fLinkSlabThick;

		public float m_fLinkSlabCutting;

		public float m_fUpRightlinkSlabCuttingX;

		public float m_fUpRightlinkSlabCuttingY;

		public float m_fDownRightlinkSlabCuttingX;

		public float m_fDownRightlinkSlabCuttingY;

		public float m_fDistLinkSlabToBeam;

		public unsafe fixed sbyte m_sPadSlabMatName[64];

		public sbyte m_chPadSlabType;

		public float m_fPadSlabLength;

		public float m_fPadSlabWidth;

		public float m_fPadSlabThick;

		public float m_fPadSlabOffset;

		public unsafe fixed sbyte m_sXBBeamWebSlabMatName[64];

		public unsafe fixed sbyte m_sXBBeamFlangeMatName[64];

		public float m_fXBBeamLength;

		public float m_fXBBeamHw;

		public float m_fXBBeamTw;

		public float m_fXBBeamWebSlabCutting;

		public float m_fXBBeamWideningLength;

		public float m_fXBBeamB1;

		public float m_fXBBeamB2;

		public float m_fXBBeamT;

		public float m_fXBBeamFlangeCuttingX;

		public float m_fXBBeamFlangeCuttingY;

		public float m_fXBBeamFlangeGrooveX;

		public float m_fXBBeamFlangeGrooveY;

		public float m_fXBBeamFlangeGrooveAngle;

		public float m_fXBBeamWeldingHoleRadius;
	}

	public struct CGSKJBeamColHHBHingLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public float m_fColH;

		public float m_fColTw;

		public float m_fColB;

		public float m_fColT;

		public float m_fBeamH;

		public float m_fBeamTw;

		public float m_fBeamB;

		public float m_fBeamT;

		public float m_fTapOfBeamToCol;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltRowMidInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltColumnEndInterval;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public sbyte m_chLinkSlabType;

		public float m_fLinkSlabLength;

		public float m_fLinkSlabHeight;

		public float m_fLinkSlabThick;

		public float m_fDistLinkSlabToBeam;
	}

	public struct CGSKJBeamColHHHHingLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public float m_fColH;

		public float m_fColTw;

		public float m_fColB;

		public float m_fColT;

		public float m_fBeamH;

		public float m_fBeamTw;

		public float m_fBeamB;

		public float m_fBeamT;

		public float m_fBeamOffset;

		public float m_fTapOfBeamToCol;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltRowMidInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltColumnMidInterval;

		public unsafe fixed sbyte m_sColReinSlabMatName[64];

		public sbyte m_chColReinSlabType;

		public float m_fColReinSlabLength;

		public float m_fColReinSlabWidth;

		public float m_fColReinSlabThick;

		public float m_fColReinSlabCutting;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public sbyte m_chLinkSlabType;

		public float m_fLinkSlabLength;

		public float m_fLinkSlabHeight;

		public float m_fLinkSlabThick;

		public float m_fDistLinkSlabToBeam;

		public unsafe fixed sbyte m_sXBBeamWebSlabMatName[64];

		public float m_fXBBeamLength;

		public float m_fXBBeamHw;

		public float m_fXBBeamTw;

		public float m_fXBBeamWebSlabCutting;

		public float m_fXBBeamB;

		public float m_fXBBeamT;

		public float m_fXBBeamFlangeCutting;
	}

	public struct CGSKJBeamBeamHHFixLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public float m_fPrimeBeamH;

		public float m_fPrimeBeamTw;

		public float m_fPrimeBeamB;

		public float m_fPrimeBeamT;

		public float m_fSecondBeamH;

		public float m_fSecondBeamTw;

		public float m_fSecondBeamB;

		public float m_fSecondBeamT;

		public float m_fTapOfMajorToSecondBeam;

		public float m_fSecondBeamUpCuttingX;

		public float m_fSecondBeamUpCuttingY;

		public float m_fSecondBeamDownCuttingX;

		public float m_fSecondBeamDownCuttingY;

		public float m_fWeldingHoleRadius;

		public unsafe fixed sbyte m_sSplintName[64];

		public unsafe fixed sbyte m_sSplintSpec[64];

		public unsafe fixed sbyte m_sSplintMatName[64];

		public float m_fSplintB;

		public float m_fSplintH;

		public float m_fSplintT;

		public float m_fDistOfSplintToBeamTop;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltRowMidInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fBoltColumnEndInterval;

		public unsafe fixed sbyte m_sReinSlabMatName[64];

		public sbyte m_chReinSlabType;

		public float m_fReinSlabWidth;

		public float m_fReinSlabHeight;

		public float m_fReinSlabThick;

		public float m_fReinSlabCuttingX;

		public float m_fReinSlabCuttingY;

		public float m_fDownReinSlabHeight;

		public unsafe fixed sbyte m_sFlangeLinkSlabMatName[64];

		public float m_fUpFlangeLinkSlabWidth;

		public float m_fUpFlangeLinkSlabLength;

		public float m_fUpFlangeLinkSlabThick;

		public float m_fDownFlangeLinkSlabWidth;

		public float m_fDownFlangeLinkSlabLength;

		public float m_fDownFlangeLinkSlabThick;

		public float m_fDownFlangeLinkSlabCuttingX;

		public float m_fDownFlangeLinkSlabCuttingY;

		public float m_fDownFlangeLinkSlabWeldJointInterval;
	}

	public struct CGSKJBeamBeamHHHingLinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public float m_fPrimeBeamH;

		public float m_fPrimeBeamTw;

		public float m_fPrimeBeamB;

		public float m_fPrimeBeamT;

		public float m_fSecondBeamH;

		public float m_fSecondBeamTw;

		public float m_fSecondBeamB;

		public float m_fSecondBeamT;

		public float m_fDownFlangeCuttingLengthOfSecondBeam;

		public float m_fBottomDistOfMajorToSecondBeam;

		public float m_fTapOfMajorToSecondBeam;

		public float m_fSecondBeamUpCuttingX;

		public float m_fSecondBeamUpCuttingY;

		public float m_fSecondBeamDownCuttingX;

		public float m_fSecondBeamDownCuttingY;

		public float m_fWeldingHoleRadius;

		public unsafe fixed sbyte m_sBoltDiam[64];

		public unsafe fixed sbyte m_sBoltClass[64];

		public unsafe fixed sbyte m_sBoltType[64];

		public int m_iBoltRowNum;

		public int m_iBoltColumnNum;

		public float m_fBoltRowInterval;

		public float m_fBoltRowMidInterval;

		public float m_fBoltColumnInterval;

		public float m_fBoltColumnMidInterval;

		public float m_fBoltColumnEndInterval;

		public unsafe fixed sbyte m_sReinSlabMatName[64];

		public sbyte m_chReinSlabType;

		public float m_fReinSlabWidth;

		public float m_fReinSlabHeight;

		public float m_fReinSlabThick;

		public float m_fReinSlabCuttingX;

		public float m_fReinSlabCuttingY;

		public unsafe fixed sbyte m_sLinkSlabMatName[64];

		public sbyte m_chLinkSlabType;

		public float m_fLinkSlabWidth;

		public float m_fLinkSlabHeight;

		public float m_fLinkSlabThick;

		public float m_fDistLinkSlabToPrimeBeam;

		public float m_fDistLinkSlabToSecondBeam;

		public float m_fUpLinkSlabCuttingX;

		public float m_fUpLinkSlabCuttingY;

		public float m_fDownLinkSlabCuttingX;

		public float m_fDownLinkSlabCuttingY;

		public float m_fUpLinkSlabCuttingRadius;
	}

	public struct CGSKJColColHHFix1LinkParam
	{
		public sbyte m_chLinkType;

		public sbyte m_chSubLinkType;

		public unsafe fixed sbyte m_sLinkNo[64];

		public float m_fRotAngleX;

		public float m_fRotAngleY;

		public float m_fRotAngleZ;

		public float m_upX;

		public float m_upY;

		public float m_upZ;

		public float m_crossX;

		public float m_crossY;

		public float m_crossZ;

		public unsafe fixed sbyte m_sLinkMatName[64];

		public float m_fSectHeight;

		public float m_fTw;

		public float m_fSectWidth;

		public float m_fT;

		public float m_fSectionInterval;

		public float m_fWeldingHoleRadius;

		public float m_fFlangeGrooveX;

		public float m_fFlangeGrooveY;

		public float m_fFlangeGrooveAngle;

		public unsafe fixed sbyte m_sPadSlabMatName[64];

		public sbyte m_chPadSlabType;

		public float m_fPadSlabLength;

		public float m_fPadSlabWidth;

		public float m_fPadSlabThick;

		public float m_fPadSlabOffset;

		public unsafe fixed sbyte m_sWebSlabBoltDiam[64];

		public unsafe fixed sbyte m_sWebSlabBoltClass[64];

		public unsafe fixed sbyte m_sWebSlabBoltType[64];

		public int m_iWebSlabBoltRowNum;

		public int m_iWebSlabBoltColumnNum;

		public float m_fWebSlabBoltRowInterval;

		public float m_fWebSlabBoltRowMidInterval;

		public float m_fWebSlabBoltColumnInterval;

		public float m_fWebSlabBoltColumnMidInterval;

		public unsafe fixed sbyte m_sWebSlabLinkSlabMatName[64];

		public float m_fWebSlabLinkSlabHeight;

		public float m_fWebSlabLinkSlabWidth;

		public float m_fWebSlabLinkSlabThick;

		public unsafe fixed sbyte m_sFlangeBoltDiam[64];

		public unsafe fixed sbyte m_sFlangeBoltClass[64];

		public unsafe fixed sbyte m_sFlangeBoltType[64];

		public int m_iFlangeBoltRowNum;

		public int m_iFlangeBoltColumnNum;

		public float m_fFlangeBoltRowInterval;

		public float m_fFlangeBoltRowMidInterval;

		public float m_fFlangeBoltColumnInterval;

		public float m_fFlangeBoltColumnMidInterval;

		public unsafe fixed sbyte m_sFlangeLinkSlabMatName[64];

		public float m_fFlangeLinkSlabHeight;

		public float m_fOutFlangeLinkSlabWidth;

		public float m_fInFlangeLinkSlabWidth;

		public float m_fOutFlangeLinkSlabThick;

		public float m_fInFlangeLinkSlabThick;
	}

	[StructLayout(LayoutKind.Explicit)]
	public struct CGraphLinkParam
	{
		[FieldOffset(0)]
		public CGSHColBottomHingLinkParam GSHColBottomHingLinkParam;

		[FieldOffset(0)]
		public CGSHColBottomFixLink GSHColBottomFixLink;

		[FieldOffset(0)]
		public CGSGJEdgeColFixVertLinkParam GSGJEdgeColFixVertLinkParam;

		[FieldOffset(0)]
		public CGSGJEdgeColFixHornLinkParam GSGJEdgeColFixHornLinkParam;

		[FieldOffset(0)]
		public CGSGJEdgeColFixSlantLinkParam GSGJEdgeColFixSlantLinkParam;

		[FieldOffset(0)]
		public CGSGJMidColFixLinkParam GSGJMidColFixLinkParam;

		[FieldOffset(0)]
		public CGSGJMidColHingLinkParam GSGJMidColHingLinkParam;

		[FieldOffset(0)]
		public CGSGJWindColHingLinkParam GSGJWindColHingLinkParam;

		[FieldOffset(0)]
		public CGSGJBeamBeamFixLinkParam GSGJBeamBeamFixLinkParam;

		[FieldOffset(0)]
		public CGSPMHJTrapeSupportLinkParam GSPMHJTrapeSupportLinkParam;

		[FieldOffset(0)]
		public CGSPMHJTriangleSupportLinkParam GSPMHJTriangleSupportLinkParam;

		[FieldOffset(0)]
		public CGSPMHJTrustSupportLinkParam GSPMHJTrustSupportLinkParam;

		[FieldOffset(0)]
		public CGSPMHJMidLinkParam GSPMHJMidLinkParam;

		[FieldOffset(0)]
		public CGSPMHJTopEndLinkParam GSPMHJTopEndLinkParam;

		[FieldOffset(0)]
		public CGSPMHJBottomEndLinkParam GSPMHJBottomEndLinkParam;

		[FieldOffset(0)]
		public CGSPMHJTopLinkParam GSPMHJTopLinkParam;

		[FieldOffset(0)]
		public CGSPMHJBottomMidLinkParam GSPMHJBottomMidLinkParam;

		[FieldOffset(0)]
		public CGSWJWQSphereLinkParam GSWJWQSphereLinkParam;

		[FieldOffset(0)]
		public CGSWJWQSupportLinkParam GSWJWQSupportLinkParam;

		[FieldOffset(0)]
		public CGSKJBeamColHHBFixLinkParam GSKJBeamColHHBFixLinkParam;

		[FieldOffset(0)]
		public CGSKJBeamColHHHFixLinkParam GSKJBeamColHHHFixLinkParam;

		[FieldOffset(0)]
		public CGSKJBeamColHHBHingLinkParam GSKJBeamColHHBHingLinkParam;

		[FieldOffset(0)]
		public CGSKJBeamColHHHHingLinkParam GSKJBeamColHHHHingLinkParam;

		[FieldOffset(0)]
		public CGSKJBeamBeamHHFixLinkParam GSKJBeamBeamHHFixLinkParam;

		[FieldOffset(0)]
		public CGSKJBeamBeamHHHingLinkParam GSKJBeamBeamHHHingLinkParam;

		[FieldOffset(0)]
		public CGSKJColColHHFix1LinkParam GSKJColColHHFix1LinkParam;
	}

	public const int NAMESTRINGLEN = 64;

	public const int LT_UNIFORCE = 41;

	public const int LT_CONFORCE = 42;

	public const int LT_LOCTRIFORCE = 43;

	public const int LT_LOCTRAPEFORCE = 44;

	public const int LT_TRAPEFORCE = 45;

	public const int LT_UNIMOMMENT = 46;

	public const int LT_CONMOMENT = 47;

	public const int LT_LINEWINDUNI = 48;

	public const int LT_PLAINUNIFORCE = 51;

	public const int LT_PLAINDISFORCE = 52;

	public const int LT_PLAINWINDUNI = 53;

	public const int LT_CUBEUNIFORCE = 61;

	public const int LT_CUBEDISFORCE = 62;

	public const int LT_POINTFORCE = 71;

	public const int LT_POINTMOMENT = 72;

	public const int LT_DELTT = 10;

	public const int LT_GRADT = 81;

	public const int CT_LOCAL1 = 10;

	public const int CT_LOCAL2 = 10;

	public const int CT_LOCAL3 = 10;

	public const int CT_GLOBALX = 10;

	public const int CT_GLOBALY = 10;

	public const int CT_GLOBALZ = 10;

	public const int GSLT_WEIGHTDEAD = 10;

	public const int GSLT_WEIGHTLIVE = 10;

	private const int MAXWAVENUM = 10;

	private const int MAXWORKNUM = 30;


	public static sbyte[] ConvertStrToAnsiArray(string str, int maxLength)
	{
		sbyte[] array = new sbyte[maxLength];
		byte[] bytes = Encoding.Unicode.GetBytes(str);
		byte[] array2 = Encoding.Convert(Encoding.Unicode, Encoding.Default, bytes);
		int num = Math.Min(array2.Length, maxLength - 1);
		for (int i = 0; i < num; i++)
		{
			array[i] = (sbyte)array2[i];
		}
		for (int j = num; j < maxLength; j++)
		{
			array[j] = 0;
		}
		return array;
	}

	public unsafe static void ConvertStrToAnsiArray(string str, int maxLength, sbyte* szValue)
	{
		byte[] bytes = Encoding.Unicode.GetBytes(str);
		byte[] array = Encoding.Convert(Encoding.Unicode, Encoding.Default, bytes);
		int num = Math.Min(array.Length, maxLength - 1);
		for (int i = 0; i < num; i++)
		{
			szValue[i] = (sbyte)array[i];
		}
		for (int j = num; j < maxLength; j++)
		{
			szValue[j] = 0;
		}
	}

	public unsafe static void CopyDynamicArrayToFixedArray_Float(float[] dArray, float* array, int arrayNum)
	{
		for (int i = 0; i < arrayNum; i++)
		{
			array[i] = 0f;
		}
		if (dArray == null)
		{
			return;
		}
		for (int j = 0; j < arrayNum; j++)
		{
			if (dArray.Length > j)
			{
				array[j] = dArray[j];
			}
		}
	}

	public unsafe static void SetLibNameAndSectName(string libName, string sectName, ref THrSectData sectData)
	{
		sbyte[] array = ConvertStrToAnsiArray(libName, 100);
		sbyte[] array2 = ConvertStrToAnsiArray(sectName, 200);
		for (int i = 0; i < 100; i++)
		{
			fixed (sbyte* libName2 = sectData.libName)
			{
				libName2[i] = array[i];
			}
		}
		for (int j = 0; j < 200; j++)
		{
			fixed (sbyte* libName2 = sectData.sectName)
			{
				libName2[j] = array2[j];
			}
		}
	}

	public unsafe static void SetLibNameAndSectName(string libName, string sectName, ref TCfSectData sectData)
	{
		sbyte[] array = ConvertStrToAnsiArray(libName, 100);
		sbyte[] array2 = ConvertStrToAnsiArray(sectName, 200);
		for (int i = 0; i < 100; i++)
		{
			fixed (sbyte* libName2 = sectData.libName)
			{
				libName2[i] = array[i];
			}
		}
		for (int j = 0; j < 200; j++)
		{
			fixed (sbyte* libName2 = sectData.sectName)
			{
				libName2[j] = array2[j];
			}
		}
	}

	private static string ConvertAnsiArrayToStr(sbyte[] ansiDatas, int maxLength)
	{
		byte[] array = new byte[maxLength];
		int num = 0;
		for (int i = 0; i < maxLength && ansiDatas[i] != 0; i++)
		{
			array[i] = (byte)ansiDatas[i];
			num++;
		}
		for (int j = num; j < maxLength; j++)
		{
			array[j] = 0;
		}
		byte[] bytes = Encoding.Convert(Encoding.Default, Encoding.Unicode, array, 0, num);
		return Encoding.Unicode.GetString(bytes, 0, num);
	}

	public unsafe static void GetLibNameAndSectName(out string libName, out string sectName, THrSectData sectData)
	{
		sbyte[] array = new sbyte[100];
		sbyte[] array2 = new sbyte[200];
		for (int i = 0; i < 100; i++)
		{
			array[i] = sectData.libName[i];
		}
		for (int j = 0; j < 200; j++)
		{
			array2[j] = sectData.sectName[j];
		}
		libName = ConvertAnsiArrayToStr(array, 100);
		sectName = ConvertAnsiArrayToStr(array2, 200);
	}

	public unsafe static void GetLibNameAndSectName(out string libName, out string sectName, TCfSectData sectData)
	{
		sbyte[] array = new sbyte[100];
		sbyte[] array2 = new sbyte[200];
		for (int i = 0; i < 100; i++)
		{
			array[i] = sectData.libName[i];
		}
		for (int j = 0; j < 200; j++)
		{
			array2[j] = sectData.sectName[j];
		}
		libName = ConvertAnsiArrayToStr(array, 100);
		sectName = ConvertAnsiArrayToStr(array2, 200);
	}

	public unsafe static CMaterialIOParam GetAInitMaterial(sbyte chMaterialType)
	{
		CMaterialIOParam result = new CMaterialIOParam
		{
			m_type = chMaterialType,
			m_fRou = -1f,
			m_fThermalDilatation = -1f
		};
		switch (chMaterialType)
		{
		case 0:
			result.Custom.m_fElasticity = -1f;
			result.Custom.m_fPossion = -1f;
			break;
		case 1:
			result.Brick.m_chBrickType = -1;
			result.Brick.m_fBrickClass = -1f;
			result.Brick.m_fMortarClass = -1f;
			result.Brick.m_fHollowRat = -1f;
			break;
		case 5:
		{
			sbyte[] array2 = ConvertStrToAnsiArray("-1", 10);
			for (int j = 0; j < 10; j++)
			{
				result.Steel.m_szMark[j] = array2[j];
			}
			break;
		}
		default:
			result.Concrete.m_chConcreteClass = -1f;
			result.Concrete.m_fMainSteel = -1f;
			result.Concrete.m_fHoopSteel = -1f;
			result.Concrete.m_fProtectThick = -1f;
			break;
		case 7:
		{
			result.SteelConcrete.m_fRou_Steel = -1f;
			result.SteelConcrete.m_fThermalDilatation_Steel = -1f;
			sbyte[] array = ConvertStrToAnsiArray("-1", 10);
			for (int i = 0; i < 10; i++)
			{
				result.SteelConcrete.m_szMark[i] = array[i];
			}
			result.SteelConcrete.m_fRou_Concrete = -1f;
			result.SteelConcrete.m_fThermalDilatation_Concrete = -1f;
			result.SteelConcrete.m_chConcreteClass = -1f;
			result.SteelConcrete.m_fMainSteel = -1f;
			result.SteelConcrete.m_fHoopSteel = -1f;
			result.SteelConcrete.m_fProtectThick = -1f;
			break;
		}
		}
		return result;
	}

	[DllImport("GsData64.dll")]
	public static extern void InitGSCAD(string pszFileName);

	[DllImport("GsData64.dll")]
	public static extern void OutStructSize();

	[DllImport("GsData64.dll")]
	public static extern IntPtr SetGSData(string pszName, byte[] GSIOParam);

	[DllImport("GsData64.dll")]
	public static extern IntPtr SetGSData(string pszName, ref CGSIOParam GSIOParam);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAGSLoad(char chLoadType, char chCoord, short oCaseNo, ref CGSLoadParam LoadParam, IntPtr pGraph);

	[DllImport("GsData64.dll")]
	public static extern bool WriteGSData(int iStdLayerNo);

	[DllImport("GsData64.dll")]
	public static extern bool WriteGSDataEx(int iStdLayerNo, float precision);

	[DllImport("GsData64.dll")]
	public static extern bool WriteGSDataForTunnel(int iStdLayerNo);

	[DllImport("GsData64.dll")]
	public static extern void ReadGSData(int iStdLayerNo);

	[DllImport("GsData64.dll")]
	public static extern void DeleteAllGSData();

	[DllImport("GsData64.dll")]
	public static extern void DeleteGSCAD();

	[DllImport("GsData64.dll")]
	public static extern void ModAxisLineEndCross(float fEndDist);

	[DllImport("GsData64.dll")]
	public static extern bool HasAxis(float x1, float y1, float x2, float y2, float x3, float y3, float x4, float y4, float fWidth, int iFormWhichAxis, float fBeamWallMinlen, float fBeamWallMaxOffset);

	[DllImport("GsData64.dll")]
	public static extern bool HasArcAxis(float p3d1X, float p3d1Y, float p3d2X, float p3d2Y, float fRadius, float fStartangle, float fEndangle, float fRadius2, float fStartangle2, float fEndangle2, float fWidth, int iFormWhichAxis, float fBeamWallMinlen, float fBeamWallMaxOffset);

	[DllImport("GsData64.dll")]
	public static extern void FormAllBeamWallAlongAxis();

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapGeneralInform(ref CGSSapGeneralInfrom Inform);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapGeneralInform(ref CGSSapGeneralInfrom Inform);

	[DllImport("GsData64.dll")]
	public static extern void GetWorkNum(ref int iWorkNum, ref sbyte chWorkCombType);

	[DllImport("GsData64.dll")]
	public static extern void GetWorkName(ref int iWorkNo, ref sbyte cWorkName, ref sbyte cSimpleWorkName);

	[DllImport("GsData64.dll")]
	public static extern void SetWorkNum(ref int iWorkNum, ref sbyte chWorkCombType);

	[DllImport("GsData64.dll")]
	public static extern void SetWorkName(ref int iWorkNo, ref sbyte cWorkName, ref sbyte cSimpleWorkName);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapQuakeInform(ref sbyte Mear, ref float Naf, ref sbyte Kd, ref sbyte Ner, ref float fHornQuakeMaxValue, ref float fPeriod, ref float Gss, ref sbyte chModeMethod, ref sbyte numangle, ref float angle, ref byte Nmode, ref sbyte TwoEq, ref sbyte Nf, ref sbyte Nw, ref float Tc, ref float Em, ref sbyte littleatticnum, ref short littleatticfloorNo, ref float Rt1, ref sbyte px, ref sbyte iNumVoLayer, ref short iVoLayer, ref sbyte chYield, ref sbyte chQuakeLevel, ref sbyte chVertQuake, ref float fMassOffsets, ref float fGam, ref sbyte chDetailQuake, ref float fMaxV0Mag, ref float fMaxKzColMag, ref sbyte chAutoNMode, ref float fMassRatio, ref byte chMaxNMode, ref float fWalkForce, ref float fSlabWeight, ref float fSlabSpan);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapQuakeInform(ref sbyte Mear, ref float Naf, ref sbyte Kd, ref sbyte Ner, ref float fHornQuakeMaxValue, ref float fPeriod, ref float Gss, ref sbyte chModeMethod, ref sbyte numangle, ref float angle, ref byte Nmode, ref sbyte TwoEq, ref sbyte Nf, ref sbyte Nw, ref float Tc, ref float Em, ref sbyte littleatticnum, ref short littleatticfloorNo, ref float Rt1, ref sbyte px, ref sbyte iNumVoLayer, ref short iVoLayer, ref sbyte chYield, ref sbyte chQuakeLevel, ref sbyte chVertQuake, ref float fMassOffsets, ref float fGam, ref sbyte chDetailQuake, ref float fMaxV0Mag, ref float fMaxKzColMag, ref sbyte chAutoNMode, ref float fMassRatio, ref byte chMaxNMode, ref float fWalkForce, ref float fSlabWeight, ref float fSlabSpan);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapGenInform(ref short Nbase, ref short nfix, ref short oTransLayerNum, ref short poTransLayerNo, ref sbyte St, ref sbyte Msme, ref float Ssaft, ref short Mvec, ref sbyte pdelt, ref sbyte Mbcm, ref sbyte Nstc, ref sbyte chColLength, ref float fVertDivideLen, ref float fHornDivideLen, ref sbyte chYXCol, ref sbyte chAllStiffSlab, ref short oBuildingInMaxNo, ref short oWeakNum, ref short oWeakNos, ref sbyte chFillWall, ref short oEnhanceNum, ref short oEnhanceNos, ref short oAnnexLayerNum, ref sbyte chSlabAffectBeamReinf, ref sbyte chPressAffectBeamReinf, ref sbyte chTallBuilding, ref sbyte chGDTallBuilding, ref sbyte chPrecast, ref sbyte chCompTowers, ref sbyte chSelfWeight, ref sbyte chCodeVersion);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapGenInform(ref short Nbase, ref short nfix, ref short oTransLayerNum, ref short poTransLayerNo, ref sbyte St, ref sbyte Msme, ref float Ssaft, ref short Mvec, ref sbyte pdelt, ref sbyte Mbcm, ref sbyte Nstc, ref sbyte chColLength, ref float fVertDivideLen, ref float fHornDivideLen, ref sbyte chYXCol, ref sbyte chAllStiffSlab, ref short oBuildingInMaxNo, ref short oWeakNum, ref short oWeakNos, ref sbyte chFillWall, ref short oEnhanceNum, ref short oEnhanceNos, ref short oAnnexLayerNum, ref sbyte chSlabAffectBeamReinf, ref sbyte chPressAffectBeamReinf, ref sbyte chTallBuilding, ref sbyte chGDTallBuilding, ref sbyte chPrecast, ref sbyte chCompTowers, ref sbyte chSelfWeight, ref sbyte chCodeVersion);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapWindInform(ref sbyte Mwin, ref float Mbwl, ref float fHeigh, ref sbyte Srg, ref sbyte Ndss, ref short Hf1, ref float Sc1, ref short Hf2, ref float Sc2, ref short Hf3, ref float Sc3, ref float fT, ref sbyte numangle, ref float angle, ref float Gss, ref sbyte chCrossWind, ref float fSt, ref float MbwlConfort, ref float GssConfort, ref float fWindMagCoef, ref sbyte chStructSectType, ref float fbBs, ref sbyte chTortWind, ref sbyte chWindVibrat);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapWindInform(ref sbyte Mwin, ref float Mbwl, ref float fHeigh, ref sbyte Srg, ref sbyte Ndss, ref short Hf1, ref float Sc1, ref short Hf2, ref float Sc2, ref short Hf3, ref float Sc3, ref float fT, ref sbyte numangle, ref float angle, ref float Gss, ref sbyte chCrossWind, ref float fSt, ref float MbwlConfort, ref float GssConfort, ref float fWindMagCoef, ref sbyte chStructSectType, ref float fbBs, ref sbyte chTortWind, ref sbyte chWindVibrat);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapModInform(ref float Blz, ref float Bk, ref float Bk800, ref float Bt, ref float Bm, ref float Tb, ref float fBeamEqMag, ref sbyte Live, ref sbyte iMaxArange, ref float frG, ref float frWater, ref float frL, ref float fwL, ref float fwLRoof, ref float fQuakeLiveDis, ref float frC, ref float fwC, ref float frEC, ref float frT, ref float fwT, ref float frS, ref float fwS, ref float frW, ref float fwW, ref float frEH, ref float frEV, ref float fQuasiLive, ref float fQuasiLiveRoof, ref float fQuasiCrane, ref float fQuasiSnow, ref float fLiveDiscounts, ref float fLiveMagCoef, ref float fCastColWallMagCoef, ref sbyte chCombEqWind);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapModInform(ref float Blz, ref float Bk, ref float Bk800, ref float Bt, ref float Bm, ref float Tb, ref float fBeamEqMag, ref sbyte Live, ref sbyte iMaxArange, ref float frG, ref float frWater, ref float frL, ref float fwL, ref float fwLRoof, ref float fQuakeLiveDis, ref float frC, ref float fwC, ref float frEC, ref float frT, ref float fwT, ref float frS, ref float fwS, ref float frW, ref float fwW, ref float frEH, ref float frEV, ref float fQuasiLive, ref float fQuasiLiveRoof, ref float fQuasiCrane, ref float fQuasiSnow, ref float fLiveDiscounts, ref float fLiveMagCoef, ref float fCastColWallMagCoef, ref sbyte chCombEqWind);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapMaterialInform(ref float Gc, ref float FIb, ref float FJb, ref float FIc, ref float FJc, ref float FIw, ref float FJwh, ref float fSlabSteel, ref float wallDensity, ref float Gs, ref sbyte chSteelNo, ref sbyte chSectionSteelNo, ref float Rn, ref short Aca, ref short Bcb, ref short iWallProtect, ref short iSlabProtect, ref float fCNCThermDilatation, ref float fSteelThermDilatation);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapMaterialInform(ref float Gc, ref float FIb, ref float FJb, ref float FIc, ref float FJc, ref float FIw, ref float FJwh, ref float fSlabSteel, ref float wallDensity, ref float Gs, ref sbyte chSteelNo, ref sbyte chSectionSteelNo, ref float Rn, ref short Aca, ref short Bcb, ref short iWallProtect, ref short iSlabProtect, ref float fCNCThermDilatation, ref float fSteelThermDilatation);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapBaseInform(ref float fMux, ref float fMuy, ref float fMuz);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapBaseInform(ref float fMux, ref float fMuy, ref float fMuz);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapDynInform(ref short iNumWave, ref sbyte szWaveName1, ref sbyte szWaveName2, ref sbyte szWaveName3, ref sbyte szWaveName4, ref sbyte szWaveName5, ref sbyte szWaveName6, ref sbyte szWaveName7, ref sbyte szWaveName8, ref sbyte szWaveName9, ref sbyte szWaveName10, ref float fPeakAccX, ref float fPeakAccY, ref float fPeakAccZ, ref float fWaveVelocity);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapDynInform(ref short iNumWave, ref sbyte szWaveName1, ref sbyte szWaveName2, ref sbyte szWaveName3, ref sbyte szWaveName4, ref sbyte szWaveName5, ref sbyte szWaveName6, ref sbyte szWaveName7, ref sbyte szWaveName8, ref sbyte szWaveName9, ref sbyte szWaveName10, ref float fPeakAccX, ref float fPeakAccY, ref float fPeakAccZ, ref float fWaveVelocity);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapYieldExtremaInform(ref int bEql2Yield, ref int bEql2Elastic, ref float fEql2HornQuakeMaxValue, ref float fEql2Tc, ref float fEql2YieldGss, ref float fEql2YieldBlz, ref float fEql2YieldBk, ref float fEql2YieldBk800, ref float fEql2ElasticGss, ref float fEql2ElasticBlz, ref float fEql2ElasticBk, ref float fEql2ElasticBk800, ref int bEql3Yield, ref int bEql3Elastic, ref float fEql3HornQuakeMaxValue, ref float fEql3Tc, ref float fEql3Period, ref float fEql3YieldGss, ref float fEql3YieldBlz, ref float fEql3YieldBk, ref float fEql3YieldBk800, ref float fEql3ElasticGss, ref float fEql3ElasticBlz, ref float fEql3ElasticBk, ref float fEql3ElasticBk800);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapYieldExtremaInform(ref int bEql2Yield, ref int bEql2Elastic, ref float fEql2HornQuakeMaxValue, ref float fEql2Tc, ref float fEql2YieldGss, ref float fEql2YieldBlz, ref float fEql2YieldBk, ref float fEql2YieldBk800, ref float fEql2ElasticGss, ref float fEql2ElasticBlz, ref float fEql2ElasticBk, ref float fEql2ElasticBk800, ref int bEql3Yield, ref int bEql3Elastic, ref float fEql3HornQuakeMaxValue, ref float fEql3Tc, ref float fEql3Period, ref float fEql3YieldGss, ref float fEql3YieldBlz, ref float fEql3YieldBk, ref float fEql3YieldBk800, ref float fEql3ElasticGss, ref float fEql3ElasticBlz, ref float fEql3ElasticBk, ref float fEql3ElasticBk800);

	[DllImport("GsData64.dll")]
	public static extern void GetGsSapBrickInform(ref sbyte structtype, ref sbyte numframe, ref sbyte framecomp, ref float splitlevel, ref sbyte floorstifftype, ref float brickweight, ref sbyte brickmaterial, ref sbyte colaffect, ref float xbltoside, ref float xbltocol, ref float beamdis1, ref float beamdis2, ref sbyte conmortar, ref float fHollowRat);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapBrickInform(ref sbyte structtype, ref sbyte numframe, ref sbyte framecomp, ref float splitlevel, ref sbyte floorstifftype, ref float brickweight, ref sbyte brickmaterial, ref sbyte colaffect, ref float xbltoside, ref float xbltocol, ref float beamdis1, ref float beamdis2, ref sbyte conmortar, ref float fHollowRat);

	[DllImport("GsData64.dll")]
	public static extern void GetSlabDesign(ref int iGJNo, ref sbyte chDesignType, ref sbyte chProof, ref sbyte chEarthquakeLevel, ref sbyte chDetailQuake, ref sbyte chFEMType, ref sbyte chDefence, ref float fwL, ref float frL, ref float fQuasiLive, ref float fSsaft, ref short oConstructOrder, ref sbyte chElasticComp, ref float fEdgeBottomRatio, ref sbyte chLoadConduct, ref sbyte m_chConcreteClass, ref float m_fMainSteel, ref float m_fHoopSteel, ref float m_fProtectThick, ref float m_fConcreteRou, ref float m_fConcreteThermalDilatation, ref sbyte szMark, ref float m_fNetSectionScale, ref float m_fSteelRou, ref float m_fSteelThermalDilatation, ref sbyte m_chBrickType, ref float m_fBrickClass, ref float m_fMortarClass, ref float m_fHollowRat, ref float m_fMu);

	[DllImport("GsData64.dll")]
	public static extern void SetSlabDesign(IntPtr pGraph, ref sbyte chDesignType, ref sbyte chProof, ref sbyte chEarthquakeLevel, ref sbyte chDetailQuake, ref sbyte chFEMType, ref sbyte chDefence, ref float fwL, ref float frL, ref float fQuasiLive, ref float fSsaft, ref short oConstructOrder, ref sbyte chElasticComp, ref float fEdgeBottomRatio, ref sbyte chLoadConduct, ref sbyte m_chConcreteClass, ref float m_fMainSteel, ref float m_fHoopSteel, ref float m_fProtectThick, ref float m_fConcreteRou, ref float m_fConcreteThermalDilatation, ref sbyte szMark, ref float m_fNetSectionScale, ref float m_fSteelRou, ref float m_fSteelThermalDilatation, ref sbyte m_chBrickType, ref float m_fBrickClass, ref float m_fMortarClass, ref float m_fHollowRat, ref float m_fMu);

	[DllImport("GsData64.dll")]
	public static extern void GetBeamDesign(ref int iGJNo, ref sbyte chDesignType, ref sbyte chXBL, ref sbyte chSupportBeam, ref sbyte chSecondClass, ref sbyte chEarthquakeLevel, ref sbyte chDetailQuake, ref sbyte chFEMType, ref sbyte chDefence, ref float fEqMag, ref float fStiffDiscount, ref float fStiffMag, ref float fMomentMag, ref float fTortDiscount, ref float fMomentMod, ref float fwL, ref float frL, ref float fQuasiLive, ref float fSsaft, ref float fDownFillWall, ref float fArcLen, ref sbyte chDensityType, ref sbyte chHornSplitNum, ref float fCond1, ref float fCond2, ref sbyte chPlasticHinge, ref short oConstructOrder, ref float fRigidLen1, ref float fRigidLen2, ref sbyte m_chConcreteClass, ref float m_fMainSteel, ref float m_fHoopSteel, ref float m_fProtectThick, ref float m_fConcreteRou, ref float m_fConcreteThermalDilatation, ref sbyte szMark, ref float m_fNetSectionScale, ref float m_fSteelRou, ref float m_fSteelThermalDilatation, ref sbyte m_chBrickType, ref float m_fBrickClass, ref float m_fMortarClass, ref float m_fHollowRat, ref float m_fMu, ref float m_fOutCompLength);

	[DllImport("GsData64.dll")]
	public static extern void SetBeamDesign(IntPtr pGraph, ref sbyte chDesignType, ref sbyte chXBL, ref sbyte chSupportBeam, ref sbyte chSecondClass, ref sbyte chEarthquakeLevel, ref sbyte chDetailQuake, ref sbyte chFEMType, ref sbyte chDefence, ref float fEqMag, ref float fStiffDiscount, ref float fStiffMag, ref float fMomentMag, ref float fTortDiscount, ref float fMomentMod, ref float fwL, ref float frL, ref float fQuasiLive, ref float fSsaft, ref float fDownFillWall, ref float fArcLen, ref sbyte chDensityType, ref sbyte chHornSplitNum, ref float fCond1, ref float fCond2, ref sbyte chPlasticHinge, ref short oConstructOrder, ref float fRigidLen1, ref float fRigidLen2, ref sbyte m_chConcreteClass, ref float m_fMainSteel, ref float m_fHoopSteel, ref float m_fProtectThick, ref float m_fConcreteRou, ref float m_fConcreteThermalDilatation, ref sbyte szMark, ref float m_fNetSectionScale, ref float m_fSteelRou, ref float m_fSteelThermalDilatation, ref sbyte m_chBrickType, ref float m_fBrickClass, ref float m_fMortarClass, ref float m_fHollowRat, ref float m_fMu, ref float m_fOutCompLength);

	[DllImport("GsData64.dll")]
	public static extern void GetColDesign(ref int iGJNo, ref sbyte chDesignType, ref sbyte chSupportCol, ref sbyte chColPos, ref sbyte chEarthquakeLevel, ref sbyte chDetailQuake, ref sbyte chFEMType, ref sbyte chDefence, ref float fBCompCoef, ref float fHCompCoef, ref float fBLength, ref float fHLength, ref float fwL, ref float frL, ref float fQuasiLive, ref float fSsaft, ref float fCond1, ref float fCond2, ref sbyte chPlasticHinge, ref short oConstructOrder, ref float fRigidLen1, ref float fRigidLen2, ref sbyte chDownCond, ref float fDownDisp, ref sbyte m_chConcreteClass, ref float m_fMainSteel, ref float m_fHoopSteel, ref float m_fProtectThick, ref float m_fConcreteRou, ref float m_fConcreteThermalDilatation, ref sbyte szMark, ref float m_fNetSectionScale, ref float m_fSteelRou, ref float m_fSteelThermalDilatation, ref sbyte m_chBrickType, ref float m_fBrickClass, ref float m_fMortarClass, ref float m_fHollowRat, ref float m_fMu);

	[DllImport("GsData64.dll")]
	public static extern void SetColDesign(IntPtr pGraph, ref sbyte chDesignType, ref sbyte chSupportCol, ref sbyte chColPos, ref sbyte chEarthquakeLevel, ref sbyte chDetailQuake, ref sbyte chFEMType, ref sbyte chDefence, ref float fBCompCoef, ref float fHCompCoef, ref float fBLength, ref float fHLength, ref float fwL, ref float frL, ref float fQuasiLive, ref float fSsaft, ref float fCond1, ref float fCond2, ref sbyte chPlasticHinge, ref short oConstructOrder, ref float fRigidLen1, ref float fRigidLen2, ref sbyte chDownCond, ref float fDownDisp, ref sbyte m_chConcreteClass, ref float m_fMainSteel, ref float m_fHoopSteel, ref float m_fProtectThick, ref float m_fConcreteRou, ref float m_fConcreteThermalDilatation, ref sbyte szMark, ref float m_fNetSectionScale, ref float m_fSteelRou, ref float m_fSteelThermalDilatation, ref sbyte m_chBrickType, ref float m_fBrickClass, ref float m_fMortarClass, ref float m_fHollowRat, ref float m_fMu);

	[DllImport("GsData64.dll")]
	public static extern void GetWallDesign(ref int iGJNo, ref sbyte chDesignType, ref sbyte chWallPos, ref sbyte chSupportWall, ref sbyte chDownToEarth, ref sbyte chShortWall, ref sbyte chEarthquakeLevel, ref sbyte chDetailQuake, ref sbyte chFEMType, ref sbyte chDefence, ref float fwL, ref float frL, ref float fQuasiLive, ref float fSsaft, ref float fVertAv, ref short oConstructOrder, ref sbyte chDownCond, ref float fDownDisp, ref sbyte chPlasticHinge, ref sbyte m_chConcreteClass, ref float m_fMainSteel, ref float m_fHoopSteel, ref float m_fProtectThick, ref float m_fConcreteRou, ref float m_fConcreteThermalDilatation, ref sbyte szMark, ref float m_fNetSectionScale, ref float m_fSteelRou, ref float m_fSteelThermalDilatation, ref sbyte m_chBrickType, ref float m_fBrickClass, ref float m_fMortarClass, ref float m_fHollowRat, ref float m_fMu);

	[DllImport("GsData64.dll")]
	public static extern void SetWallDesign(IntPtr pGraph, ref sbyte chDesignType, ref sbyte chWallPos, ref sbyte chSupportWall, ref sbyte chDownToEarth, ref sbyte chShortWall, ref sbyte chEarthquakeLevel, ref sbyte chDetailQuake, ref sbyte chFEMType, ref sbyte chDefence, ref float fwL, ref float frL, ref float fQuasiLive, ref float fSsaft, ref float fVertAv, ref short oConstructOrder, ref sbyte chDownCond, ref float fDownDisp, ref sbyte chPlasticHinge, ref sbyte m_chConcreteClass, ref float m_fMainSteel, ref float m_fHoopSteel, ref float m_fProtectThick, ref float m_fConcreteRou, ref float m_fConcreteThermalDilatation, ref sbyte szMark, ref float m_fNetSectionScale, ref float m_fSteelRou, ref float m_fSteelThermalDilatation, ref sbyte m_chBrickType, ref float m_fBrickClass, ref float m_fMortarClass, ref float m_fHollowRat, ref float m_fMu);

	[DllImport("GsData64.dll")]
	public static extern int GetGJHoleNum(ref int iGJNo);

	[DllImport("GsData64.dll")]
	public static extern void GetGJHoleParam(ref int iLoadNo, ref int iGJNo, ref float fX, ref float fY, ref float fB, ref float fH);

	[DllImport("GsData64.dll")]
	public static extern void SetGJHoleParam(IntPtr pGraph, ref float fX, ref float fY, ref float fB, ref float fH);

	[DllImport("GsData64.dll")]
	public static extern int GetGJLoadNum(ref int iGJNo);

	[DllImport("GsData64.dll")]
	public static extern void GetGJLoadParam(ref int iLoadNo, ref int iGJNo, ref sbyte chLoadType, ref short oCaseNo, ref sbyte chCoord, ref float pValues1, ref float pValue2, ref CGSLoadIOParams pGSLoadParams);

	[DllImport("GsData64.dll")]
	public static extern void SetGJLoadParam(IntPtr pGraph, ref sbyte chLoadType, ref short oCaseNo, ref sbyte chCoord, ref float pValues1, ref float pValue2, ref CGSLoadIOParams pGSLoadParams);

	[DllImport("GsData64.dll")]
	public static extern void SetLayerInform(int numLayer, IntPtr[] Inform);

	[DllImport("GsData64.dll")]
	public static extern bool ReadGSGenAndLayerInform();

	[DllImport("GsData64.dll")]
	public static extern int WriteAStdLayerToParam(int iStdNo);

	[DllImport("GsData64.dll")]
	public static extern int WriteAStdLayerColAndBeamToParam(int iStdNo);

	[DllImport("GsData64.dll")]
	public static extern void GetAGJParam(int iGJNo, byte[] pParams);

	[DllImport("GsData64.dll")]
	public static extern void GetStdLayerInform(ref int number, ref int geostdfloor);

	[DllImport("GsData64.dll")]
	public static extern int GetJianHeigh(int sscad, float bheigh, ref float bottomh, ref int iJianForEveryLayers, ref float fJianHeight);

	[DllImport("GsData64.dll")]
	public static extern void SetStdLayerInform(ref int number, ref int geostdfloor);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapGeneralInform2(ref int iFloorNum);

	[DllImport("GsData64.dll")]
	public static extern void SetLayerHeight(ref int iFloorNum, ref float geofloor);

	[DllImport("GsData64.dll")]
	public static extern void GetLayerMatInform(ref sbyte pchColConcreteClass, ref sbyte pchBeamConcreteClass, ref sbyte pchSlabConcreteClass, ref float pfMortarIntensityClass, ref float pfBrickIntensityClass, ref int piTowerNo);

	[DllImport("GsData64.dll")]
	public static extern void SetLayerMatInform(ref sbyte pchColConcreteClass, ref sbyte pchBeamConcreteClass, ref sbyte pchSlabConcreteClass, ref float pfMortarIntensityClass, ref float pfBrickIntensityClass, ref int piTowerNo);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAPlanSlab(ref int iEdgeNum, ref float fT, ref float fXs, ref float fYs, ref float fZs);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAPlanSlabWithBound(ref int iEdgeNum, ref float fT, ref int iBound1, ref int iBound2, ref int iBound3, ref int iBound4, ref int iBound5, ref int iBound6, ref int iBound7, ref int iBound8, ref int iBound9, ref int iBound10, ref int iBound11, ref int iBound12, ref int iBound13, ref int iBound14, ref int iBound15, ref float fXs1, ref float fXs2, ref float fXs3, ref float fXs4, ref float fXs5, ref float fXs6, ref float fXs7, ref float fXs8, ref float fXs9, ref float fXs10, ref float fXs11, ref float fXs12, ref float fXs13, ref float fXs14, ref float fXs15, ref float fYs1, ref float fYs2, ref float fYs3, ref float fYs4, ref float fYs5, ref float fYs6, ref float fYs7, ref float fYs8, ref float fYs9, ref float fYs10, ref float fYs11, ref float fYs12, ref float fYs13, ref float fYs14, ref float fYs15, ref float fZs1, ref float fZs2, ref float fZs3, ref float fZs4, ref float fZs5, ref float fZs6, ref float fZs7, ref float fZs8, ref float fZs9, ref float fZs10, ref float fZs11, ref float fZs12, ref float fZs13, ref float fZs14, ref float fZs15);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAWallWithHeigh(int chLink1, int chLink2, ref float fx1, ref float fy1, ref float fz1, ref float fx2, ref float fy2, ref float fz2, ref float fx3, ref float fy3, ref float fz3, ref float fx4, ref float fy4, ref float fz4, ref float fT);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAWall(int iWallType, ref float fx1, ref float fy1, ref float fz1, ref float fx2, ref float fy2, ref float fz2, ref float fT);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAnAxisNo2(ref CGSIOParamAxisNo pGSIOParam);

	[DllImport("GsData64.dll")]
	public static extern void SetGsSapGeneralInformForTunnel(ref float x_maxsize, ref float y_maxsize, ref float x_minsize, ref float y_minsize, ref int Nbase, ref int nfix, ref float Naf, ref char Kd, ref char Ner, ref char Nf, ref char Nw, ref float FIb, ref float FJb, ref float FIc, ref float FJc, ref float FIw, ref float FJwh, ref float fSlabSteel, ref float fMux, ref float fMuy, ref float fMuz, ref float fBaseMaxPress, ref float fFloorLoad, ref float fEarthHeight, ref float fWaterHeight, ref char Mear, ref float fLiveLoadOnTunnelBottom, ref float fLiveLoadOnTunnelTop, ref float fSlabGuardLoad, ref float fOutWallFloorLoad, ref float fInnerWallLiveLoad, ref float fWallGuardLoad, ref float fEarthSelfWeight);

	[DllImport("GsData64.dll")]
	public static extern IntPtr SetEarthMatData(ref float x0, ref float y0, ref char numlayer, ref float thick1, ref float thick2, ref float thick3, ref float thick4, ref float thick5, ref float thick6, ref float thick7, ref float thick8, ref float thick9, ref float thick10, ref float thick11, ref float thick12, ref float thick13, ref float thick14, ref float thick15, ref float Es1, ref float Es2, ref float Es3, ref float Es4, ref float Es5, ref float Es6, ref float Es7, ref float Es8, ref float Es9, ref float Es10, ref float Es11, ref float Es12, ref float Es13, ref float Es14, ref float Es15);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAGSPlainUniForce(IntPtr pGraph, char chCoord, int oCaseNo, ref float fF);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAGSPlainDisForce(IntPtr pGraph, char chCoord, int oCaseNo, ref float fF1, ref float fF2, ref float fF3, ref float fF4);

	[DllImport("GsData64.dll")]
	public static extern void GetGJDHYZNum(ref int iGJNo, ref sbyte szNum, ref sbyte chDir);

	[DllImport("GsData64.dll")]
	public static extern void SetGJDHYZNum(IntPtr pGraph, ref sbyte szNum, ref sbyte chDir);

	[DllImport("GsData64.dll")]
	public static extern IntPtr SetColHat(IntPtr pGraph, ref SColHat colHat);

	[DllImport("GsData64.dll")]
	public static extern IntPtr SetBJM(IntPtr pGraph, ref SBJM bjm);

	[DllImport("GsData64.dll")]
	public static extern IntPtr SetMaterial(IntPtr pGraph, ref CMaterialIOParam param);

	[DllImport("GsData64.dll")]
	public static extern void SetGJNo(IntPtr pGraph, int iNo);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormATN(float x, float y);

	[DllImport("GsData64.dll")]
	public static extern IntPtr SetGSNodeData(float x, float y, float z, float rotateAngleZ, sbyte chLinkType, sbyte chSubLinkType, ref CGraphLinkParam param);

	[DllImport("GsData64.dll")]
	public static extern IntPtr FormAPlanTower(ref sbyte sName, ref int iCornerNumber, ref float fXs, ref float fYs, ref float fZs);
}
