//! Hide only the locally controlled character and its gear in first person.
class ISA_FC_OwnBody
{
	protected ChimeraCharacter m_Character;
	protected ref array<IEntity> m_aHidden = {};

	ChimeraCharacter Update()
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(SCR_PlayerController.GetLocalControlledEntity());
		if (!character)
		{
			Show();
			return null;
		}

		CharacterControllerComponent control = character.GetCharacterController();
		if (control && !control.IsInThirdPersonView() && !SCR_EditorManagerEntity.IsOpenedInstance())
		{
			if (character != m_Character)
			{
				Show();
				m_Character = character;
			}
			Hide(character);
		}
		else
			Show();

		return character;
	}

	//! Gear and weapons hang on the body, so the whole tree goes; what was shown is remembered
	protected void Hide(IEntity entity)
	{
		if (entity.GetFlags() & EntityFlags.VISIBLE)
		{
			entity.ClearFlags(EntityFlags.VISIBLE, false);
			m_aHidden.Insert(entity);
		}
		IEntity child = entity.GetChildren();
		while (child)
		{
			Hide(child);
			child = child.GetSibling();
		}
	}

	void Show()
	{
		foreach (IEntity entity : m_aHidden)
		{
			if (entity)
				entity.SetFlags(EntityFlags.VISIBLE, false);
		}
		m_aHidden.Clear();
		m_Character = null;
	}
}
