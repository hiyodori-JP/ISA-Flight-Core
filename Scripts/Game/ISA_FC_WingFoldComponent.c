//! Only prefabs with this component add the travel of folding wings to the network stream.
[ComponentEditorProps(category: "ISA FC", description: "Wings that fold for the deck: synchronizes them. The aircraft's data turns them on (Aero: Wing Fold)")]
class ISA_FC_WingFoldComponentClass : ScriptComponentClass
{
}

class ISA_FC_WingFoldComponent : ScriptComponent
{
	protected int m_iWord;                      // as last sent or received
	protected static const int ORDER = 1 << 8;  // above the travel in bits 0..7

	static int Word(ISA_FC_Inputs inputs, ISA_FC_State state)
	{
		int word = Math.Round(Math.Clamp(state.m_fFold, 0, 1) * 255);
		if (inputs.m_bFold)
			word |= ORDER;
		return word;
	}

	static bool Valid(int word)
	{
		return word >= 0 && word < ORDER * 2;
	}

	static void Restore(int word, ISA_FC_Inputs inputs, ISA_FC_State state)
	{
		int travel = word & 255;
		state.m_fFold = travel / 255.0;
		inputs.m_bFold = (word & ORDER) != 0;
	}

	//! The aircraft is set up: it takes what came before it was, as for a player who joins
	void Begin(ISA_FC_Inputs inputs, ISA_FC_State state)
	{
		Restore(m_iWord, inputs, state);
	}

	void Send(bool server, RplId aircraft, ISA_FC_Inputs inputs, ISA_FC_State state)
	{
		m_iWord = Word(inputs, state);
		if (server)
		{
			Rpc(RpcDo_Fold, m_iWord);
			return;
		}
		SCR_PlayerController controller = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (controller)
			controller.ISA_FC_SendFold(aircraft, m_iWord);
	}

	void ReceiveFromPilot(int word)
	{
		if (Take(word))
			Rpc(RpcDo_Fold, word);
	}

	//! \return false if the word is none, or the wings of this aircraft do not fold
	protected bool Take(int word)
	{
		ISA_FC_AircraftComponent plane = Plane();
		if (!Valid(word) || !plane || !plane.GetState().m_bFolds)
			return false;
		m_iWord = word;
		Restore(word, plane.GetInputs(), plane.GetState());
		return true;
	}

	protected ISA_FC_AircraftComponent Plane()
	{
		return ISA_FC_AircraftComponent.Cast(GetOwner().FindComponent(ISA_FC_AircraftComponent));
	}

	[RplRpc(RplChannel.Unreliable, RplRcver.Broadcast)]
	protected void RpcDo_Fold(int word)
	{
		ISA_FC_AircraftComponent plane = Plane();
		if (plane && !ISA_VC_Crew.IsLocal(plane.GetPilot()))
			Take(word);
	}

	override bool RplSave(ScriptBitWriter writer)
	{
		ISA_FC_AircraftComponent plane = Plane();
		if (plane && plane.GetState().m_bFolds)
			m_iWord = Word(plane.GetInputs(), plane.GetState());
		writer.WriteInt(m_iWord);
		return true;
	}

	override bool RplLoad(ScriptBitReader reader)
	{
		int word;
		reader.ReadInt(word);
		if (!Valid(word))
			return false;
		// kept for Begin if the aircraft is not set up yet
		m_iWord = word;
		Take(word);
		return true;
	}
}
