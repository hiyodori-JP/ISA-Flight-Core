//! Only prefabs with this component add a pair of engine channels to the network stream.
[ComponentEditorProps(category: "ISA FC", description: "Independent engines, hydraulics and cabin pressure for two-engine jets")]
class ISA_FC_TwinSystemsComponentClass : ScriptComponentClass
{
}

class ISA_FC_TwinSystemsComponent : ScriptComponent
{
	ref ISA_FC_TwinSystems m_Systems = new ISA_FC_TwinSystems(ISA_VC_Power.OFF);

	void Send(bool server, RplId aircraft)
	{
		int settings = m_Systems.Settings();
		vector left = m_Systems.Channel(m_Systems.m_Left);
		vector right = m_Systems.Channel(m_Systems.m_Right);
		vector meters = m_Systems.Instruments();
		int starting = m_Systems.Starting();
		if (server)
			Rpc(RpcDo_Twin, settings, left, right, meters, starting);
		else
		{
			SCR_PlayerController controller = SCR_PlayerController.Cast(GetGame().GetPlayerController());
			if (controller)
				controller.ISA_FC_SendTwin(aircraft, settings, left, right, meters, starting);
		}
	}

	void ReceiveFromPilot(int settings, vector left, vector right, vector meters, int starting)
	{
		if (m_Systems.Read(settings, left, right, meters, starting))
			Rpc(RpcDo_Twin, settings, left, right, meters, starting);
	}

	[RplRpc(RplChannel.Unreliable, RplRcver.Broadcast)]
	protected void RpcDo_Twin(int settings, vector left, vector right, vector meters, int starting)
	{
		ISA_FC_AircraftComponent plane = ISA_FC_AircraftComponent.Cast(GetOwner().FindComponent(ISA_FC_AircraftComponent));
		if (plane && !ISA_VC_Crew.IsLocal(plane.GetPilot()))
			m_Systems.Read(settings, left, right, meters, starting);
	}

	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteInt(m_Systems.Settings());
		writer.WriteVector(m_Systems.Channel(m_Systems.m_Left));
		writer.WriteVector(m_Systems.Channel(m_Systems.m_Right));
		writer.WriteVector(m_Systems.Instruments());
		writer.WriteInt(m_Systems.Starting());
		return true;
	}

	override bool RplLoad(ScriptBitReader reader)
	{
		int settings, starting;
		vector left, right, meters;
		reader.ReadInt(settings);
		reader.ReadVector(left);
		reader.ReadVector(right);
		reader.ReadVector(meters);
		reader.ReadInt(starting);
		return m_Systems.Read(settings, left, right, meters, starting);
	}
}
