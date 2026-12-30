// The parachute of an ejection seat. Like the aircraft it has no rigid body: the script works out where it is and
// writes the transform.
//
// The server spawns it, so every machine has one. The occupant's own machine flies it (the server for an AI) and
// sends its place through the player controller to the server, which passes it on. Should the occupant's connection
// go, or nothing be heard for a while, the server flies it down.

enum ISA_FC_EChute
{
	DEPLOYING,
	OPEN,
	LANDED
}

[ComponentEditorProps(category: "ISA/Flight Core", description: "Descent of an ejection seat's parachute")]
class ISA_FC_ParachuteComponentClass : ScriptComponentClass
{
}

class ISA_FC_ParachuteComponent : ScriptComponent
{
	[Attribute("100", desc: "Occupant and canopy [kg]", category: "Descent")]
	protected float m_fMass;
	[Attribute("10", desc: "Rate of descent at sea level, canopy open [m/s]. The real C-9 comes down at about 7", category: "Descent")]
	protected float m_fTerminalVelocity;
	[Attribute("2", desc: "Time the canopy takes to fill [s]", category: "Descent")]
	protected float m_fDeployTime;
	[Attribute("12", desc: "Opening shock is held to this [g]", category: "Descent")]
	protected float m_fMaxShock;
	[Attribute("8", desc: "Speed through the air ahead [m/s]. 0: straight down", category: "Descent")]
	protected float m_fGlideSpeed;
	[Attribute("0.6", desc: "Turn at full roll input [rad/s]", category: "Descent")]
	protected float m_fTurnRate;
	[Attribute("2", desc: "Added to the rate of descent in a full turn [m/s]", category: "Descent")]
	protected float m_fTurnSink;
	[Attribute("20", desc: "Bank shown in a full turn [deg]", category: "Descent")]
	protected float m_fMaxBank;
	[Attribute("8", desc: "Removed this long after the occupant has left it on the ground [s]", category: "Descent")]
	protected float m_fRemoveAfter;
	[Attribute("{6C2F1A7E9B4DEC21}Prefabs/Parachute/ISA_FC_Canopy_C9.et", UIWidgets.ResourcePickerThumbnail, desc: "Canopy with its lines. Origin at the seated occupant, up along Y", params: "et", category: "Looks")]
	protected ResourceName m_sCanopy;
	[Attribute("0.56", desc: "Height of the risers' lower ends in the canopy model [m]", category: "Looks")]
	protected float m_fShoulder;

	protected static const string SEAT = "Pilot";
	protected static const int DOOR = 0;
	protected static const float MAX_STEP = 0.05;
	protected static const float SEND_INTERVAL = 0.1;
	protected static const float SNAP_DISTANCE = 30;
	protected static const float SILENCE = 5;         // [s] without news before the server takes over
	protected static const float AWAIT = 6;           // [s] the occupant may take to change seats
	protected static const float VERIFY = 1.5;        // [s] after which the change of seats is checked
	protected static const float BOARD_RETRY = 0.1;
	protected static const float BOARD_TIMEOUT = 3;
	protected static const int EXIT_TRIES = 10;
	protected static const float LATE = 2;            // [s] joining later than this, the canopy is not seen flying off
	protected static const float FRESH = 0.5;         // [s] younger than this it is started from the beginning
	protected static const float CLEAR = 0.7;         // [s] before anything but the terrain is landed on
	protected static const float TRACE_HEIGHT = 150;  // [m] above ground from where roofs and decks are looked for
	protected static const float SMALLEST = 0.15;     // canopy's width as it leaves the seat
	protected static const float COLLAPSE = 2.5;      // [s]
	protected static const float COLLAPSE_REACH = 6.5;
	protected static const float BODY_CDA = 0.6;      // [m2] occupant and seat alone, about 50 m/s

	protected static ref array<ISA_FC_ParachuteComponent> s_aAll;

	// what the server tells everybody
	[RplProp()]
	protected bool m_bSet;
	[RplProp()]
	protected int m_iPlayer;                          // 0: an AI
	[RplProp()]
	protected RplId m_OccupantId = RplId.Invalid();
	[RplProp()]
	protected RplId m_PlaneId = RplId.Invalid();
	[RplProp()]
	protected int m_iSeat;
	[RplProp()]
	protected vector m_vStart;                        // [m/s]
	[RplProp()]
	protected vector m_vPlaneVelocity;
	[RplProp()]
	protected vector m_vSeatAt;                       // occupant's place in the aircraft
	[RplProp()]
	protected float m_fFreeFallTime;
	[RplProp()]
	protected bool m_bServerFlies;

	protected RplComponent m_Rpl;
	protected IEntity m_Occupant;
	protected IEntity m_Canopy;
	protected IEntity m_Seat;
	protected ResourceName m_sSeatModel;
	protected bool m_bActive;
	protected ISA_FC_EChute m_eState = ISA_FC_EChute.DEPLOYING;
	protected float m_fAlive;
	protected float m_fTime;                          // since the canopy began to open
	protected float m_fFreeFall;                      // left until it does
	protected float m_fDragArea;                      // [m2] canopy open
	protected float m_fDeploy;                        // 0..1, share of the area
	protected vector m_vVelocity;
	protected float m_fYaw;                           // [rad] 0 = +Z, right positive
	protected float m_fRoll;

	protected float m_fSendWait;
	protected float m_fSilent;
	protected vector m_vTargetPos;
	protected float m_fTargetYaw;
	protected float m_fTargetRoll;
	protected bool m_bLate;                           // the server's state came with it
	protected bool m_bLateLanded;
	protected float m_fLateAge;
	protected vector m_vLatePos;

	protected float m_fVerify;
	protected bool m_bBoarding;
	protected float m_fBoardWait;
	protected float m_fBoardLeft;
	protected int m_iExitTries;
	protected float m_fEmpty;
	protected float m_fLanded;
	protected IEntity m_TracePlane;

	protected vector m_vCanopyUp = "0 1 0";
	protected float m_fCanopyTall = 1;
	protected float m_fCanopyFlat = 1;
	protected float m_fCanopyAnchor;
	protected float m_fFullAt = -1;
	protected float m_fSlope;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		m_Rpl = RplComponent.Cast(owner.FindComponent(RplComponent));
		m_fCanopyAnchor = m_fShoulder;
		SetEventMask(owner, EntityEvent.FRAME);
	}

	override void OnDelete(IEntity owner)
	{
		All().RemoveItem(this);
		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	protected static array<ISA_FC_ParachuteComponent> All()
	{
		if (!s_aAll)
			s_aAll = {};
		return s_aAll;
	}

	//! On his way from the aircraft to a parachute
	static bool IsAwaited(IEntity character)
	{
		if (!character)
			return false;
		foreach (ISA_FC_ParachuteComponent chute : All())
		{
			if (chute && chute.m_Occupant == character && chute.m_fAlive < AWAIT && chute.m_eState != ISA_FC_EChute.LANDED)
				return true;
		}
		return false;
	}

	//! In a parachute that has not landed yet
	static bool IsHanging(IEntity character)
	{
		if (!character)
			return false;
		foreach (ISA_FC_ParachuteComponent chute : All())
		{
			if (chute && chute.m_eState != ISA_FC_EChute.LANDED && ISA_VC_Crew.IsAboard(character, chute.GetOwner()))
				return true;
		}
		return false;
	}

	//! Height of the terrain or the water
	static float SurfaceAt(BaseWorld world, vector pos)
	{
		float ground = world.GetSurfaceY(pos[0], pos[2]);
		if (world.IsOcean())
			ground = Math.Max(ground, ISA_VC_Environment.WaterAt(world, pos));
		return ground;
	}

	int GetOccupantPlayer()
	{
		return m_iPlayer;
	}

	protected bool IsServer()
	{
		return !m_Rpl || !m_Rpl.IsProxy();
	}

	protected static int LocalPlayer()
	{
		PlayerController controller = GetGame().GetPlayerController();
		if (!controller)
			return 0;
		return controller.GetPlayerId();
	}

	//! This machine seats and unseats the occupant
	protected bool OwnsOccupant()
	{
		if (m_iPlayer > 0)
			return m_iPlayer == LocalPlayer();
		return IsServer();
	}

	//! This machine works out the descent
	protected bool Flies()
	{
		if (m_bServerFlies)
			return IsServer();
		return OwnsOccupant();
	}

	protected bool Connected()
	{
		return m_iPlayer > 0 && GetGame().GetPlayerManager().IsPlayerConnected(m_iPlayer);
	}

	protected ISA_FC_AircraftComponent Plane()
	{
		IEntity plane = ISA_FC_Sensor.EntityOf(m_PlaneId);
		if (!plane)
			return null;
		return ISA_FC_AircraftComponent.Cast(plane.FindComponent(ISA_FC_AircraftComponent));
	}

	protected BaseCompartmentSlot Slot()
	{
		BaseCompartmentManagerComponent seats = BaseCompartmentManagerComponent.Cast(GetOwner().FindComponent(BaseCompartmentManagerComponent));
		if (!seats)
			return null;
		return seats.FindCompartmentByName(SEAT);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: right after it has been spawned
	void Setup(IEntity occupant, ISA_FC_AircraftComponent plane, int seat, vector velocity)
	{
		m_bSet = true;
		m_iPlayer = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(occupant);
		m_OccupantId = ISA_FC_Sensor.IdOf(occupant);
		m_PlaneId = ISA_FC_Sensor.IdOf(plane.GetOwner());
		m_iSeat = seat;
		m_vStart = velocity;
		m_vPlaneVelocity = plane.GetState().m_vVelocity;
		m_vSeatAt = plane.GetOwner().CoordToLocal(occupant.GetOrigin());
		m_fFreeFallTime = plane.GetData().m_Ejection.m_fFreeFall;
		Replication.BumpMe();
		Start(occupant);
	}

	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_eState == ISA_FC_EChute.LANDED);
		writer.WriteVector(GetOwner().GetOrigin());
		writer.WriteVector(m_vVelocity);
		writer.WriteVector(Vector(m_fYaw, m_fDeploy, m_fAlive));
		return true;
	}

	override bool RplLoad(ScriptBitReader reader)
	{
		vector values;
		reader.ReadBool(m_bLateLanded);
		reader.ReadVector(m_vLatePos);
		reader.ReadVector(m_vVelocity);
		reader.ReadVector(values);
		m_fYaw = values[0];
		m_fDeploy = values[1];
		m_fLateAge = values[2];
		m_bLate = true;
		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Once on every machine
	protected void Start(IEntity occupant)
	{
		m_bActive = true;
		All().Insert(this);
		if (!occupant)
			occupant = ISA_FC_Sensor.EntityOf(m_OccupantId);
		m_Occupant = occupant;

		// 2 m g = rho CdA v^2 at the rate of descent asked for
		float sink = Math.Max(m_fTerminalVelocity, 0.5);
		m_fDragArea = 2 * m_fMass * ISA_FC_Math.GRAVITY / (ISA_FC_Math.SEA_DENSITY * sink * sink);
		m_vTargetPos = GetOwner().GetOrigin();
		if (m_bLate && m_bLateLanded)
		{
			m_eState = ISA_FC_EChute.LANDED;
			return;
		}
		if (m_bLate && m_fLateAge > FRESH)
		{
			m_fAlive = m_fLateAge;
			m_vTargetPos = m_vLatePos;
		}
		else
		{
			vector ahead = GetOwner().GetWorldTransformAxis(2);
			m_vVelocity = m_vStart;
			m_fYaw = Math.Atan2(ahead[0], ahead[2]);
			m_fDeploy = 0;
		}
		m_fFreeFall = Math.Max(m_fFreeFallTime - m_fAlive, 0);
		m_fTargetYaw = m_fYaw;
		MakeCanopy();
		LeaveAircraft(m_fAlive < LATE);
		if (OwnsOccupant())
			ChangeSeats();
	}

	//------------------------------------------------------------------------------------------------
	//! Looks: the aircraft's canopy flies off, and its seat's model comes along under the parachute
	protected void LeaveAircraft(bool flying)
	{
		ISA_FC_AircraftComponent plane = Plane();
		if (System.IsConsoleApp() || !plane || !plane.GetData().m_Ejection)
			return;
		ISA_FC_EjectionData data = plane.GetData().m_Ejection;
		IEntity owner = plane.GetOwner();
		vector mat[4];
		// the first seat to go takes the canopy with it
		if (flying && plane.TakeCanopy())
		{
			IEntity canopy = plane.Attachment(data.m_sCanopyAttachment);
			ISA_FC_PartData canopyPart = plane.GetData().FindPart(data.m_sCanopyAttachment);
			if (canopy && canopyPart)
			{
				vector frame[4];
				owner.GetWorldTransform(frame);
				canopy.GetWorldTransform(mat);
				ISA_FC_EjectionDebrisComponent.Throw(owner.GetWorld(), canopyPart.m_sModel, mat,
					m_vPlaneVelocity + frame[1] * data.m_fCanopySpeed - frame[2] * 5, "0 150 20");
			}
		}
		if (m_iSeat < 0 || !data.m_aSeats || m_iSeat >= data.m_aSeats.Count())
			return;
		ISA_FC_PartData seat = plane.GetData().FindPart(data.m_aSeats[m_iSeat].m_sAttachment);
		if (!seat)
			return;
		m_sSeatModel = seat.m_sModel;
		m_Seat = ISA_FC_Ordnance.Model(owner.GetWorld(), m_sSeatModel, GetOwner().GetOrigin());
		if (!m_Seat)
			return;
		// an ordinary child: the parachute has no mesh for a proxy to be drawn with
		GetOwner().AddChild(m_Seat, -1);
		Math3D.MatrixIdentity4(mat);
		mat[3] = seat.m_vHinge - m_vSeatAt;
		m_Seat.SetLocalTransform(mat);
	}

	//------------------------------------------------------------------------------------------------
	//! The occupant's machine: from one seat to the other, never in the open air between them
	protected void ChangeSeats()
	{
		ChimeraCharacter person = ChimeraCharacter.Cast(m_Occupant);
		BaseCompartmentSlot slot = Slot();
		if (!person || !slot)
			return;
		CompartmentAccessComponent access = person.GetCompartmentAccessComponent();
		if (!access || slot.GetOccupant())
			return;
		ISA_FC_Ejection.s_bTransfer = true;
		bool moved = access.GetInVehicle(GetOwner(), slot, true, -1, ECloseDoorAfterActions.INVALID, false);
		ISA_FC_Ejection.s_bTransfer = false;
		if (moved)
			m_fVerify = VERIFY;
		else
			LeaveAndBoard();
	}

	//! The long way round, if the direct one is refused
	protected void LeaveAndBoard()
	{
		IEntity plane = ISA_FC_Sensor.EntityOf(m_PlaneId);
		if (plane && ISA_VC_Crew.IsAboard(m_Occupant, plane))
		{
			ISA_FC_Ejection.s_bTransfer = true;
			ISA_VC_Crew.Leave(plane, m_Occupant, -1, false);
			ISA_FC_Ejection.s_bTransfer = false;
		}
		m_bBoarding = true;
		m_fBoardLeft = BOARD_TIMEOUT;
		m_fBoardWait = 0;
	}

	protected void StepBoarding(float dt)
	{
		if (m_fVerify > 0)
		{
			m_fVerify -= dt;
			if (m_fVerify <= 0 && m_Occupant && !ISA_VC_Crew.IsAboard(m_Occupant, GetOwner()))
			{
				CompartmentAccessComponent access = CompartmentAccessComponent.Cast(m_Occupant.FindComponent(CompartmentAccessComponent));
				if (access && access.IsGettingIn())
					m_fVerify = 0.2;
				else
					LeaveAndBoard();
			}
		}
		if (!m_bBoarding)
			return;
		m_fBoardLeft -= dt;
		m_fBoardWait -= dt;
		if (m_fBoardWait <= 0)
		{
			m_fBoardWait = BOARD_RETRY;
			if (ISA_VC_Crew.Enter(GetOwner(), Slot(), m_Occupant))
				m_bBoarding = false;
		}
		if (!m_bBoarding || m_fBoardLeft > 0)
			return;
		m_bBoarding = false;
		m_Occupant = null;
		Print("[ISA_FC] ejection: the occupant could not be moved to the parachute", LogLevel.WARNING);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnFrame(IEntity owner, float timeSlice)
	{
		if (!m_bSet)
			return;
		if (!m_bActive)
			Start(null);
		float dt = Math.Min(timeSlice, MAX_STEP);
		if (dt <= 0)
			return;
		m_fAlive += timeSlice;
		if (m_eState == ISA_FC_EChute.LANDED)
		{
			StepCollapse(owner, dt);
			StepRemoval(owner, timeSlice);
			return;
		}
		StepBoarding(dt);
		if (!Flies())
			StepSilence(timeSlice);
		if (Flies())
			Fly(owner, dt);
		else
			Follow(owner, dt);
	}

	//------------------------------------------------------------------------------------------------
	protected void Fly(IEntity owner, float dt)
	{
		BaseWorld world = owner.GetWorld();
		vector pos = owner.GetOrigin();
		StepDeploy(dt);
		ShowCanopy();
		float steer = Steer();

		float density, sound;
		ISA_FC_Math.Atmosphere(pos[1] - ISA_VC_Environment.SeaLevel(world), density, sound);
		// a turn lets air out: the area that slows the fall gets smaller
		float sink = Math.Max(m_fTerminalVelocity, 0.5);
		float turning = sink + m_fTurnSink * Math.AbsFloat(steer);
		float area = Math.Max(m_fDragArea * m_fDeploy * (sink * sink) / (turning * turning), BODY_CDA);

		m_vVelocity[1] = m_vVelocity[1] - ISA_FC_Math.GRAVITY * dt;
		vector ahead = Vector(Math.Sin(m_fYaw), 0, Math.Cos(m_fYaw));
		vector wind = m_vVelocity - ahead * (m_fGlideSpeed * m_fDeploy);
		float speed = wind.Length();
		if (speed > 0.01)
		{
			float slowing = Math.Min(0.5 * density * area * speed * speed / m_fMass, m_fMaxShock * ISA_FC_Math.GRAVITY);
			// never past standing still in the air within one step
			m_vVelocity = m_vVelocity - wind * (Math.Min(slowing * dt, speed) / speed);
		}

		m_fYaw += steer * m_fTurnRate * m_fDeploy * dt;
		m_fRoll = ISA_VC_Math.Lag(m_fRoll, steer * m_fMaxBank * Math.DEG2RAD, 0.5, dt);
		vector from = pos;
		pos = pos + m_vVelocity * dt;
		float ground = LandingAt(world, from, pos);
		if (pos[1] <= ground + 0.1)
		{
			pos[1] = ground;
			m_fRoll = 0;
			Write(owner, pos);
			// told before the occupant gets out: the server lets nobody out of a parachute in the air
			Send(0, true);
			Land(owner);
			return;
		}
		Write(owner, pos);
		Send(dt, false);
	}

	//! Fills with the square of the time
	protected void StepDeploy(float dt)
	{
		m_fDeploy = 0;
		if (m_fFreeFall > 0)
		{
			m_fFreeFall -= dt;
			return;
		}
		m_fTime += dt;
		float share = Math.Min(m_fTime / Math.Max(m_fDeployTime, 0.1), 1);
		m_fDeploy = share * share;
		if (share >= 1)
			m_eState = ISA_FC_EChute.OPEN;
	}

	//! The aircraft's own roll controls
	protected float Steer()
	{
		if (!ISA_VC_Crew.IsLocal(m_Occupant) || !ISA_VC_Crew.IsAboard(m_Occupant, GetOwner()))
			return 0;
		InputManager input = GetGame().GetInputManager();
		input.ActivateContext("ISA_FC_FlightContext");
		float keys = input.GetActionValue("ISA_FC_RollRight") - input.GetActionValue("ISA_FC_RollLeft");
		return Math.Clamp(keys + input.GetActionValue("ISA_FC_RollAxis"), -1, 1);
	}

	protected void Write(IEntity owner, vector pos)
	{
		vector ahead = Vector(Math.Sin(m_fYaw), 0, Math.Cos(m_fYaw));
		vector right = ISA_VC_Math.Cross("0 1 0", ahead);
		vector mat[4];
		mat[1] = Vector(0, Math.Cos(m_fRoll), 0) + right * Math.Sin(m_fRoll);
		mat[0] = ISA_VC_Math.Cross(mat[1], ahead);
		mat[2] = ahead;
		mat[3] = pos;
		owner.SetWorldTransform(mat);
		owner.Update();
	}

	//------------------------------------------------------------------------------------------------
	//! Terrain, water, roofs and decks. Trees are fallen through, nobody is left on a branch
	protected float LandingAt(BaseWorld world, vector from, vector to)
	{
		float ground = SurfaceAt(world, to);
		if (m_fAlive < CLEAR || to[1] - ground > TRACE_HEIGHT)
			return ground;
		TraceParam trace = new TraceParam();
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		trace.LayerMask = EPhysicsLayerPresets.Projectile;
		trace.Start = Vector(to[0], Math.Max(from[1], to[1]) + 1, to[2]);
		trace.End = Vector(to[0], to[1] - 0.3, to[2]);
		m_TracePlane = ISA_FC_Sensor.EntityOf(m_PlaneId);
		float share = world.TraceMove(trace, LandingFilter);
		if (share >= 1 || trace.TraceNorm[1] < 0.3)
			return ground;
		return Math.Max(ground, trace.Start[1] + (trace.End[1] - trace.Start[1]) * share);
	}

	protected bool LandingFilter(notnull IEntity e, vector start = "0 0 0", vector dir = "0 0 0")
	{
		IEntity root = e.GetRootParent();
		if (!root)
			root = e;
		if (root == GetOwner() || root == m_Occupant || root == m_TracePlane)
			return false;
		if (BaseTree.Cast(e) || TreeEntity.Cast(e) || ChimeraCharacter.Cast(root))
			return false;
		return !root.FindComponent(ISA_FC_EjectionDebrisComponent) && !root.FindComponent(ISA_FC_ParachuteComponent);
	}

	//------------------------------------------------------------------------------------------------
	protected void Send(float dt, bool landed)
	{
		m_fSendWait -= dt;
		if (!landed && m_fSendWait > 0)
			return;
		m_fSendWait = SEND_INTERVAL;
		vector pos = GetOwner().GetOrigin();
		vector pose = Vector(m_fYaw, m_fRoll, m_fDeploy);
		if (IsServer())
		{
			if (landed)
				Rpc(RpcDo_Landed, pos, m_fYaw);
			else
				Rpc(RpcDo_State, pos, m_vVelocity, pose);
			return;
		}
		SCR_PlayerController controller = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (controller && m_Rpl)
			controller.ISA_FC_SendChute(m_Rpl.Id(), pos, m_vVelocity, pose, landed);
	}

	//! Server: from the occupant's machine
	void Receive(vector pos, vector velocity, vector pose, bool landed)
	{
		if (m_bServerFlies)
			return;
		m_fSilent = 0;
		if (landed)
		{
			ApplyLanded(pos, pose[0]);
			Rpc(RpcDo_Landed, pos, pose[0]);
			return;
		}
		Apply(pos, velocity, pose);
		Rpc(RpcDo_State, pos, velocity, pose);
	}

	[RplRpc(RplChannel.Unreliable, RplRcver.Broadcast)]
	protected void RpcDo_State(vector pos, vector velocity, vector pose)
	{
		Apply(pos, velocity, pose);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Broadcast)]
	protected void RpcDo_Landed(vector pos, float yaw)
	{
		ApplyLanded(pos, yaw);
	}

	protected void Apply(vector pos, vector velocity, vector pose)
	{
		if (Flies() || m_eState == ISA_FC_EChute.LANDED)
			return;
		m_vTargetPos = pos;
		m_vVelocity = velocity;
		m_fTargetYaw = pose[0];
		m_fTargetRoll = pose[1];
		m_fDeploy = pose[2];
	}

	protected void ApplyLanded(vector pos, float yaw)
	{
		if (Flies() || m_eState == ISA_FC_EChute.LANDED)
			return;
		m_fYaw = yaw;
		m_fRoll = 0;
		Write(GetOwner(), pos);
		Land(GetOwner());
	}

	//! The other machines: after what was last heard, carried on with its velocity
	protected void Follow(IEntity owner, float dt)
	{
		m_vTargetPos = m_vTargetPos + m_vVelocity * dt;
		vector pos = owner.GetOrigin() + m_vVelocity * dt;
		float share = Math.Min(1, 6 * dt);
		if (vector.Distance(pos, m_vTargetPos) > SNAP_DISTANCE)
			pos = m_vTargetPos;
		else
			pos = pos + (m_vTargetPos - pos) * share;
		float turn = Math.Mod(m_fTargetYaw - m_fYaw, Math.PI2);
		if (turn > Math.PI)
			turn -= Math.PI2;
		else if (turn < -Math.PI)
			turn += Math.PI2;
		m_fYaw += turn * share;
		m_fRoll += (m_fTargetRoll - m_fRoll) * share;
		Write(owner, pos);
		if (m_fDeploy > 0)
			ShowCanopy();
	}

	//! Server: the occupant's machine is gone or silent
	protected void StepSilence(float dt)
	{
		if (!IsServer() || m_bServerFlies)
			return;
		m_fSilent += dt;
		if (Connected() && m_fSilent < SILENCE)
			return;
		m_bServerFlies = true;
		Replication.BumpMe();
		m_fFreeFall = 0;
		if (m_fDeploy > 0)
			m_fTime = Math.Sqrt(Math.Min(m_fDeploy, 1)) * m_fDeployTime;
		else
			m_fFreeFall = Math.Max(m_fFreeFallTime - m_fAlive, 0);
	}

	//------------------------------------------------------------------------------------------------
	protected void Land(IEntity owner)
	{
		m_eState = ISA_FC_EChute.LANDED;
		m_fLanded = 0;
		m_fEmpty = 0;
		m_iExitTries = 0;
		if (m_Seat)
		{
			vector mat[4];
			m_Seat.GetWorldTransform(mat);
			SCR_EntityHelper.DeleteEntityAndChildren(m_Seat);
			ISA_FC_EjectionDebrisComponent.Throw(owner.GetWorld(), m_sSeatModel, mat, vector.Zero, vector.Zero, true);
		}
		if (OwnsOccupant() || (IsServer() && !Connected()))
			GetOut();
	}

	//! Tried again until he is out: removing the parachute would remove him with it
	protected void GetOut()
	{
		IEntity owner = GetOwner();
		if (!owner || !m_Occupant || !ISA_VC_Crew.IsAboard(m_Occupant, owner))
			return;
		if (m_iExitTries >= EXIT_TRIES)
		{
			Print("[ISA_FC] ejection: the occupant could not leave the parachute, it stays", LogLevel.WARNING);
			return;
		}
		m_iExitTries++;
		if (m_iExitTries <= 2)
			ISA_VC_Crew.Leave(owner, m_Occupant, DOOR, false);
		else
			StandUp(owner);
		GetGame().GetCallqueue().CallLater(GetOut, 500, false);
	}

	//! Without the door: beside the parachute, or right under it on a roof, a deck or the water
	protected void StandUp(IEntity owner)
	{
		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(m_Occupant.FindComponent(CompartmentAccessComponent));
		if (!access)
			return;
		vector at = owner.GetOrigin();
		if (at[1] < owner.GetWorld().GetSurfaceY(at[0], at[2]) + 0.5)
		{
			at = at + owner.GetWorldTransformAxis(0) * 0.8;
			at[1] = owner.GetWorld().GetSurfaceY(at[0], at[2]);
		}
		at[1] = at[1] + 0.05;
		vector mat[4];
		ISA_FC_Ejection.Upright(owner.GetWorldTransformAxis(2), at, mat);
		access.GetOutVehicle_NoDoor(mat, false, false, true);
	}

	protected void StepRemoval(IEntity owner, float dt)
	{
		if (!IsServer())
			return;
		BaseCompartmentSlot slot = Slot();
		if (slot && slot.GetOccupant())
		{
			m_fEmpty = 0;
			return;
		}
		m_fEmpty += dt;
		if (m_fEmpty >= m_fRemoveAfter)
			SCR_EntityHelper.DeleteEntityAndChildren(owner);
	}

	//------------------------------------------------------------------------------------------------
	// The canopy as seen

	protected void MakeCanopy()
	{
		if (System.IsConsoleApp())
			return;
		IEntity owner = GetOwner();
		m_Canopy = ISA_FC_Ordnance.Model(owner.GetWorld(), m_sCanopy, owner.GetOrigin());
		if (!m_Canopy)
			return;
		owner.AddChild(m_Canopy, -1);
		m_Canopy.ClearFlags(EntityFlags.VISIBLE, true);
		PoseCanopy(SMALLEST);
	}

	protected void PoseCanopy(float wide)
	{
		if (!m_Canopy)
			return;
		vector side = Vector(1, 0, 0) - m_vCanopyUp * m_vCanopyUp[0];
		if (side.LengthSq() < 0.01)
			side = Vector(0, 0, 1) - m_vCanopyUp * m_vCanopyUp[2];
		side.Normalize();
		vector mat[4];
		mat[0] = side * wide;
		mat[1] = m_vCanopyUp * m_fCanopyTall;
		mat[2] = ISA_VC_Math.Cross(side, m_vCanopyUp) * wide * m_fCanopyFlat;
		// it swings about the shoulders
		mat[3] = Vector(0, m_fCanopyAnchor, 0) - mat[1] * m_fShoulder;
		m_Canopy.SetLocalTransform(mat);
	}

	//! The lines stretch out behind first, then the cloth fills and comes overhead; open, it breathes and sways
	protected void ShowCanopy()
	{
		if (!m_Canopy || m_fFreeFall > 0)
			return;
		m_Canopy.SetFlags(EntityFlags.VISIBLE, true);
		float now = ISA_FC_Sensor.Now();
		vector up = "0 1 0";
		float wide;
		if (m_fDeploy < 1)
		{
			float open = Math.Sqrt(Math.Max(m_fDeploy, 0));
			vector trail = GetOwner().VectorToLocal(m_vVelocity * -1);
			if (trail.LengthSq() > 1)
				up = Vector(0, open + 0.05, 0) + trail.Normalized() * (1 - open);
			if (up.LengthSq() < 0.01)
				up = "0 1 0";
			m_fCanopyTall = Math.Min(1, 0.3 + 2 * open);
			wide = SMALLEST + (1 - SMALLEST) * open;
		}
		else
		{
			if (m_fFullAt < 0)
				m_fFullAt = now;
			float since = now - m_fFullAt;
			float sway = 0.035 * Math.Clamp(since / 2, 0, 1);
			up = Vector(sway * Math.Sin(now * 0.9), 1, sway * Math.Sin(now * 0.7));
			wide = 0.07 * Math.Pow(2.718, -1.3 * since) * Math.Sin(4.5 * since) + 0.01 * Math.Sin(1.9 * since);
			m_fCanopyTall = 1 - 0.5 * wide;
			wide += 1;
		}
		m_vCanopyUp = up.Normalized();
		PoseCanopy(wide);
	}

	//! Down: it goes over the way it was drifting and settles along the slope
	protected void StepCollapse(IEntity owner, float dt)
	{
		if (!m_Canopy || m_fLanded >= COLLAPSE)
			return;
		if (m_fLanded == 0)
		{
			vector at = owner.GetOrigin();
			float rise = SurfaceAt(owner.GetWorld(), at + owner.GetWorldTransformAxis(2) * COLLAPSE_REACH) - at[1];
			m_fSlope = Math.Clamp(Math.Atan2(rise, COLLAPSE_REACH) * Math.RAD2DEG, -40, 40);
		}
		m_fLanded += dt;
		float share = Math.Clamp(m_fLanded / COLLAPSE, 0, 1);
		share = share * share * (3 - 2 * share);
		float over = (86 - m_fSlope) * share * Math.DEG2RAD;
		m_vCanopyUp = Vector(0, Math.Cos(over), Math.Sin(over));
		m_fCanopyTall = 1;
		m_fCanopyFlat = 1 - 0.75 * share;
		m_fCanopyAnchor = m_fShoulder * (1 - 0.8 * share);
		PoseCanopy(1 - 0.25 * share);
		owner.Update();
	}
}
