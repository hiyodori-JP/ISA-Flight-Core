//! Shared gate for local gameplay input while another UI has focus.
class ISA_FC_InputGuard
{
	static bool IsBlocked(bool includeWheelMenu = true)
	{
		if (includeWheelMenu && ISA_FC_WheelMenu.HasFocus())
			return true;
		MenuManager menus = GetGame().GetMenuManager();
		if (menus && (menus.IsAnyDialogOpen() || (menus.IsAnyMenuOpen() && !ISA_FC_CockpitMenu.CursorOut())))
			return true;
		if (SCR_EditorManagerEntity.IsOpenedInstance() || GetGame().GetInputManager().IsActionActive("ChatEscape"))
			return true;
		SCR_PlayerController controller = SCR_PlayerController.Cast(GetGame().GetPlayerController());
		if (!controller)
			return false;
		SCR_VONController von = SCR_VONController.Cast(controller.FindComponent(SCR_VONController));
		if (!von || !von.GetVONMenu())
			return false;
		SCR_RadialMenu radial = von.GetVONMenu().GetRadialMenu();
		return radial && radial.IsOpened();
	}
}
