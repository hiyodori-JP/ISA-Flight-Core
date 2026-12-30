// Ejection. The pilot pulls the handle (cockpit switch FC_EJECT), the server confirms him and puts one parachute
// over every configured seat that is taken. Each machine then blows its own copy of the canopy off, and the machine
// that owns the occupant moves him straight from the aircraft's seat to the parachute's.
// Aircraft without m_Ejection in their data are not touched.

class ISA_FC_Ejection
{
	static const ResourceName PARACHUTE = "{6C2F1A7E9B4DEC20}Prefabs/Parachute/ISA_FC_Parachute.et";
	protected static const float REQUEST_GAP = 2;     // [s] the handle pulled again within this counts once
	protected static float s_fLastRequest = -100;

	//! Lifts the core's rule against leaving a moving aircraft for the moment of the transfer
	static bool s_bTransfer;

	//------------------------------------------------------------------------------------------------
	//! The pilot's machine
	static void Request(ISA_FC_AircraftComponent plane)
	{
		if (!plane || !plane.GetData().m_Ejection || plane.HasEjected() || plane.GetState().m_bCrashed)
			return;
		float now = ISA_FC_Sensor.Now();
		if (now >= s_fLastRequest && now - s_fLastRequest < REQUEST_GAP)
			return;
		s_fLastRequest = now;
		ISA_FC_CockpitMenu.Shut();
		if (plane.IsServer())
		{
			Server(plane);
			return;
		}
		SCR_PlayerController controller = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		RplId id = ISA_FC_Sensor.IdOf(plane.GetOwner());
		if (controller && id != RplId.Invalid())
			controller.ISA_FC_SendEject(id);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: everybody out
	static void Server(ISA_FC_AircraftComponent plane)
	{
		ISA_FC_EjectionData data = plane.GetData().m_Ejection;
		if (!data || !data.m_aSeats || plane.HasEjected() || plane.GetState().m_bCrashed || !plane.GetPilot())
			return;
		plane.ServerEjected();
		foreach (int i, ISA_FC_EjectionSeatData seat : data.m_aSeats)
		{
			if (seat.m_fDelay > 0)
				GetGame().GetCallqueue().CallLater(Fire, seat.m_fDelay * 1000, false, plane, i);
			else
				Fire(plane, i);
		}
	}

	protected static void Fire(ISA_FC_AircraftComponent plane, int index)
	{
		if (!plane || !plane.GetOwner() || plane.GetState().m_bCrashed)
			return;
		IEntity owner = plane.GetOwner();
		ISA_FC_EjectionData data = plane.GetData().m_Ejection;
		ISA_FC_EjectionSeatData seat = data.m_aSeats[index];
		BaseCompartmentManagerComponent seats = BaseCompartmentManagerComponent.Cast(owner.FindComponent(BaseCompartmentManagerComponent));
		IEntity occupant = ISA_VC_Crew.Occupant(seats, seat.m_sSlot);
		if (!occupant || ISA_FC_ParachuteComponent.IsAwaited(occupant))
			return;

		ISA_FC_State state = plane.GetState();
		ResourceName prefab = PARACHUTE;
		if (!data.m_sParachute.IsEmpty())
			prefab = data.m_sParachute;
		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return;
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		vector frame[4];
		Upright(state.m_vForward, occupant.GetOrigin() + state.m_vUp * data.m_fClearance, frame);
		for (int axis = 0; axis < 4; axis++)
			params.Transform[axis] = frame[axis];
		IEntity chute = GetGame().SpawnEntityPrefab(resource, owner.GetWorld(), params);
		if (!chute)
			return;
		ISA_FC_ParachuteComponent component = ISA_FC_ParachuteComponent.Cast(chute.FindComponent(ISA_FC_ParachuteComponent));
		if (component)
			component.Setup(occupant, plane, index, state.m_vVelocity + state.m_vUp * data.m_fSeatSpeed);
		else
			SCR_EntityHelper.DeleteEntityAndChildren(chute);
	}

	//! Level, facing the way of the given direction
	static void Upright(vector forward, vector at, out vector mat[4])
	{
		vector ahead = Vector(forward[0], 0, forward[2]);
		if (ahead.LengthSq() < 0.000001)
			ahead = "0 0 1";
		ahead.Normalize();
		mat[1] = "0 1 0";
		mat[2] = ahead;
		mat[0] = ISA_VC_Math.Cross(mat[1], ahead);
		mat[3] = at;
	}
}

//------------------------------------------------------------------------------------------------
[ComponentEditorProps(category: "ISA/Flight Core", description: "A canopy or seat let go by an ejection. Falls, lies for a while and is removed")]
class ISA_FC_EjectionDebrisComponentClass : ScriptComponentClass
{
}

//! Local to each machine, for looks only
class ISA_FC_EjectionDebrisComponent : ScriptComponent
{
	protected static const ResourceName PREFAB = "{6C2F1A7E9B4DEC22}Prefabs/Parachute/ISA_FC_EjectionDebris.et";
	protected static const float LIFE = 40;           // [s] at most
	protected static const float GROUND_LIFE = 15;    // [s] once it lies
	protected static const float DRAG = 0.12;         // [1/s]

	protected bool m_bActive;
	protected bool m_bLies;
	protected float m_fAge;
	protected float m_fLain;
	protected vector m_vVelocity;
	protected vector m_vAngles;
	protected vector m_vSpin;

	//------------------------------------------------------------------------------------------------
	//! \param spin [deg/s] yaw, pitch, roll
	//! \param lies it is on the ground already
	static void Throw(BaseWorld world, ResourceName model, vector mat[4], vector velocity, vector spin, bool lies = false)
	{
		if (model.IsEmpty())
			return;
		IEntity debris = ISA_FC_Ordnance.Model(world, PREFAB, mat[3]);
		if (!debris)
			return;
		debris.SetWorldTransform(mat);
		IEntity part = ISA_FC_Ordnance.Model(world, model, mat[3]);
		if (part)
		{
			// an ordinary child: the holder has no mesh for a proxy to be drawn with
			debris.AddChild(part, -1);
			vector local[4];
			Math3D.MatrixIdentity4(local);
			part.SetLocalTransform(local);
		}
		ISA_FC_EjectionDebrisComponent component = ISA_FC_EjectionDebrisComponent.Cast(debris.FindComponent(ISA_FC_EjectionDebrisComponent));
		if (!component)
			return;
		component.m_bActive = true;
		component.m_bLies = lies;
		component.m_vVelocity = velocity;
		component.m_vSpin = spin;
		component.m_vAngles = debris.GetYawPitchRoll();
	}

	override void OnPostInit(IEntity owner)
	{
		SetEventMask(owner, EntityEvent.FRAME);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnFrame(IEntity owner, float timeSlice)
	{
		if (!m_bActive)
			return;
		float dt = Math.Min(timeSlice, 0.05);
		m_fAge += dt;
		if (m_bLies)
			m_fLain += dt;
		if (m_fAge > LIFE || m_fLain > GROUND_LIFE)
		{
			m_bActive = false;
			SCR_EntityHelper.DeleteEntityAndChildren(owner);
			return;
		}
		if (m_bLies)
			return;

		m_vVelocity[1] = m_vVelocity[1] - ISA_FC_Math.GRAVITY * dt;
		m_vVelocity = m_vVelocity * Math.Max(0, 1 - DRAG * dt);
		m_vAngles = m_vAngles + m_vSpin * dt;
		vector pos = owner.GetOrigin() + m_vVelocity * dt;
		float ground = ISA_FC_ParachuteComponent.SurfaceAt(owner.GetWorld(), pos);
		if (pos[1] <= ground)
		{
			pos[1] = ground;
			m_bLies = true;
		}
		owner.SetYawPitchRoll(m_vAngles);
		owner.SetOrigin(pos);
		owner.Update();
	}
}
