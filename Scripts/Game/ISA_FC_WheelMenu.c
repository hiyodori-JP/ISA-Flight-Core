//! Register one provider per local system. The menu takes a snapshot of the item indices on opening.
//! Keep their meanings stable while open. Titles, labels and single-line reasons may use #stringtable IDs.
class ISA_FC_WheelMenuProvider
{
	//! Called before enumeration and again before reading or executing a displayed item.
	bool IsAvailable(IEntity aircraft) { return false; }
	string GetTitle() { return ""; }
	int GetItemCount() { return 0; }
	string GetItemLabel(int i) { return ""; }
	bool IsItemEnabled(int i, out string reason) { return false; }
	void Execute(int i) {}
}

class ISA_FC_WheelMenuItem
{
	ISA_FC_WheelMenuProvider m_Provider;
	int m_iIndex;
	string m_sLabel;
}

//! Local HUD list owned by the pilot controller.
class ISA_FC_WheelMenu
{
	protected static const string CONTEXT = "ISA_FC_WheelMenuContext";
	protected static const string TOGGLE = "ISA_FC_LsoMenu";
	protected static const string UP = "ISA_FC_WheelMenuUp";
	protected static const string DOWN = "ISA_FC_WheelMenuDown";
	protected static const string EXECUTE = "ISA_FC_WheelMenuExecute";
	protected static const string CLOSE = "ISA_FC_WheelMenuClose";
	protected static const ResourceName FONT = "{D3E75BCBECEB273E}UI/Fonts/NotoSans/NotoSans-Enhanced-Regular-JP-KOR-SC-LAT.fnt";
	protected static const int FLAGS = WidgetFlags.VISIBLE | WidgetFlags.IGNORE_CURSOR | WidgetFlags.NOFOCUS;
	protected static const int WIDTH = 540;
	protected static const int PADDING = 16;
	protected static const int ROW_START = 46;
	protected static const int ROW_HEIGHT = 47;
	protected static const int MAX_ROWS = 7;
	protected static const int TEXT = 0xFFF1F6F8;
	protected static const int DISABLED = 0xFFA9B2BA;

	protected static ref array<ref ISA_FC_WheelMenuProvider> s_aProviders;
	protected static ISA_FC_WheelMenu s_Focus;

	protected IEntity m_Aircraft;
	protected Widget m_wParent;
	protected Widget m_wRoot;
	protected CanvasWidget m_wCanvas;
	protected RichTextWidget m_wHint;
	protected ref array<TextWidget> m_aLabels = {};
	protected ref array<TextWidget> m_aReasons = {};
	protected ref array<ref ISA_FC_WheelMenuItem> m_aItems = {};
	protected ref array<ref CanvasWidgetCommand> m_aCommands = {};
	protected int m_iSelected;
	protected int m_iFirst;
	protected int m_iHighlight;
	protected string m_sHintDevice;
	protected float m_fNotice;

	protected static array<ref ISA_FC_WheelMenuProvider> Providers()
	{
		if (!s_aProviders)
			s_aProviders = {};
		return s_aProviders;
	}

	static void Register(ISA_FC_WheelMenuProvider provider)
	{
		if (provider && Providers().Find(provider) < 0)
			Providers().Insert(provider);
	}

	static void Unregister(ISA_FC_WheelMenuProvider provider)
	{
		Providers().RemoveItem(provider);
	}

	static bool HasFocus()
	{
		return s_Focus != null;
	}

	void ISA_FC_WheelMenu(IEntity aircraft, Widget parent)
	{
		m_Aircraft = aircraft;
		m_wParent = parent;
	}

	void Close()
	{
		if (s_Focus == this)
			s_Focus = null;
		if (m_wRoot)
			m_wRoot.RemoveFromHierarchy();
		m_wRoot = null;
		m_wCanvas = null;
		m_wHint = null;
		m_aItems.Clear();
		m_aLabels.Clear();
		m_aReasons.Clear();
		m_aCommands.Clear();
		m_fNotice = 0;
		m_sHintDevice = "";
		m_iSelected = 0;
		m_iFirst = 0;
		m_iHighlight = -1;
	}

	//! True also on the closing frame so that a closing input cannot reach a flight command.
	bool Update(InputManager input, float dt, bool eligible, bool blocked)
	{
		if (!eligible)
		{
			if (m_wRoot)
				Close();
			return false;
		}
		if (blocked)
			return false;

		if (s_Focus != this)
		{
			if (input.GetActionTriggered(TOGGLE))
				Open(input);
			return s_Focus == this && m_fNotice <= 0;
		}

		if (input.GetActionTriggered(TOGGLE) || input.GetActionTriggered(CLOSE))
		{
			Close();
			return true;
		}
		if (m_fNotice > 0)
		{
			m_fNotice -= dt;
			if (m_fNotice <= 0)
				Close();
			else
				input.ActivateContext("ISA_FC_PanelCloseContext");
			return false;
		}

		input.ActivateContext(CONTEXT);
		float scroll = input.GetActionValue("ISA_FC_WheelMenuScroll");
		int count = m_aItems.Count();
		if (input.GetActionTriggered(UP) || scroll > 0)
			m_iSelected = (m_iSelected + count - 1) % count;
		else if (input.GetActionTriggered(DOWN) || scroll < 0)
			m_iSelected = (m_iSelected + 1) % count;

		if (input.GetActionTriggered(EXECUTE))
		{
			ISA_FC_WheelMenuItem item = m_aItems[m_iSelected];
			string reason;
			if (ReadItem(item, reason))
				item.m_Provider.Execute(item.m_iIndex);
		}
		if (s_Focus == this)
			Draw(input);
		return true;
	}

	protected void Open(InputManager input)
	{
		Close();
		string title = "#ISA_FC_WheelMenu_Title";
		foreach (ISA_FC_WheelMenuProvider provider : Providers())
		{
			if (!provider.IsAvailable(m_Aircraft))
				continue;
			int count = provider.GetItemCount();
			if (count <= 0)
				continue;
			if (m_aItems.IsEmpty())
			{
				string providerTitle = provider.GetTitle();
				if (!providerTitle.IsEmpty())
					title = providerTitle;
			}
			else
				title = "#ISA_FC_WheelMenu_Title";
			for (int i = 0; i < count; i++)
			{
				ISA_FC_WheelMenuItem item = new ISA_FC_WheelMenuItem();
				item.m_Provider = provider;
				item.m_iIndex = i;
				item.m_sLabel = provider.GetItemLabel(i);
				m_aItems.Insert(item);
			}
		}

		int rows = Math.Min(m_aItems.Count(), MAX_ROWS);
		int height = ROW_START + rows * ROW_HEIGHT;
		if (rows > 0)
			height += 42;
		m_wRoot = GetGame().GetWorkspace().CreateWidget(WidgetType.FrameWidgetTypeID, FLAGS, null, 80, m_wParent);
		FrameSlot.SetAnchorMin(m_wRoot, 0, 0.22);
		FrameSlot.SetAnchorMax(m_wRoot, 0, 0.22);
		FrameSlot.SetPos(m_wRoot, 24, 0);
		FrameSlot.SetSize(m_wRoot, WIDTH, height);
		m_wCanvas = CanvasWidget.Cast(CreateWidget(WidgetType.CanvasWidgetTypeID, 0, 0, WIDTH, height, 0));
		AddRect(0, 0, WIDTH, height, 0xEB141E27);
		TextWidget heading = AddText(9, 28, 22);
		s_Focus = this;
		if (rows == 0)
		{
			SetText(heading, "#ISA_FC_WheelMenu_Empty");
			m_wCanvas.SetDrawCommands(m_aCommands);
			m_fNotice = 1.4;
			input.ActivateContext("ISA_FC_PanelCloseContext");
			return;
		}

		SetText(heading, title);
		for (int row = 0; row < rows; row++)
		{
			int y = ROW_START + row * ROW_HEIGHT;
			m_aLabels.Insert(AddText(y + 2, 24, 19));
			TextWidget reason = AddText(y + 24, 20, 15);
			reason.SetColorInt(DISABLED);
			m_aReasons.Insert(reason);
		}
		m_wHint = RichTextWidget.Cast(AddText(height - 34, 28, 15, WidgetType.RichTextWidgetTypeID));
		input.ActivateContext(CONTEXT);
		Draw(input);
	}

	protected bool ReadItem(ISA_FC_WheelMenuItem item, out string reason)
	{
		ISA_FC_WheelMenuProvider provider = item.m_Provider;
		reason = "#ISA_FC_WheelMenu_Unavailable";
		if (!provider || Providers().Find(provider) < 0 || !provider.IsAvailable(m_Aircraft) || item.m_iIndex >= provider.GetItemCount())
			return false;

		item.m_sLabel = provider.GetItemLabel(item.m_iIndex);
		string detail;
		bool enabled = provider.IsItemEnabled(item.m_iIndex, detail);
		if (!detail.IsEmpty())
			reason = detail;
		return enabled;
	}

	protected void Draw(InputManager input)
	{
		int rows = m_aLabels.Count();
		m_iFirst = Math.Clamp(m_iFirst, Math.Max(0, m_iSelected - rows + 1), m_iSelected);
		int selectedRow = m_iSelected - m_iFirst;
		if (m_iHighlight != selectedRow)
		{
			if (m_aCommands.Count() > 1)
				m_aCommands.RemoveOrdered(1);
			AddRect(8, ROW_START + selectedRow * ROW_HEIGHT, WIDTH - 16, ROW_HEIGHT - 2, 0xFF2A5066);
			m_wCanvas.SetDrawCommands(m_aCommands);
			m_iHighlight = selectedRow;
		}

		for (int row = 0; row < rows; row++)
		{
			ISA_FC_WheelMenuItem item = m_aItems[m_iFirst + row];
			string reason;
			bool enabled = ReadItem(item, reason);
			int colour = TEXT;
			if (!enabled)
				colour = DISABLED;
			m_aLabels[row].SetColorInt(colour);
			SetText(m_aLabels[row], item.m_sLabel);
			m_aReasons[row].SetVisible(!enabled);
			if (!enabled)
				SetText(m_aReasons[row], reason);
		}
		string device = "keyboard";
		if (input.GetLastUsedInputDevice() == EInputDeviceType.GAMEPAD)
			device = "gamepad";
		if (device != m_sHintDevice)
		{
			m_sHintDevice = device;
			m_wHint.SetTextFormat("#ISA_FC_WheelMenu_Hint", Hint(UP, device), Hint(DOWN, device),
				Hint(EXECUTE, device), Hint(TOGGLE, "keyboard"), Hint(CLOSE, "keyboard"));
		}
	}

	protected string Hint(string action, string device)
	{
		return string.Format("<action name='%1' mode='text' device='%2'/>", action, device);
	}

	protected void SetText(TextWidget widget, string text)
	{
		text = WidgetManager.Translate(text);
		if (widget.GetText() != text)
			widget.SetText(text);
	}

	protected Widget CreateWidget(WidgetType type, int x, int y, int width, int height, int sort)
	{
		Widget widget = GetGame().GetWorkspace().CreateWidget(type, FLAGS, null, sort, m_wRoot);
		FrameSlot.SetAnchorMin(widget, 0, 0);
		FrameSlot.SetAnchorMax(widget, 0, 0);
		FrameSlot.SetPos(widget, x, y);
		FrameSlot.SetSize(widget, width, height);
		return widget;
	}

	protected TextWidget AddText(int y, int height, int size, WidgetType type = WidgetType.TextWidgetTypeID)
	{
		TextWidget text = TextWidget.Cast(CreateWidget(type, PADDING, y, WIDTH - 2 * PADDING, height, 1));
		text.SetFont(FONT);
		text.SetExactFontSize(size);
		text.SetColorInt(TEXT);
		return text;
	}

	protected void AddRect(int x, int y, int width, int height, int colour)
	{
		WorkspaceWidget workspace = GetGame().GetWorkspace();
		float left = workspace.DPIScale(x);
		float top = workspace.DPIScale(y);
		float right = workspace.DPIScale(x + width);
		float bottom = workspace.DPIScale(y + height);
		PolygonDrawCommand rect = new PolygonDrawCommand();
		rect.m_iColor = colour;
		rect.m_Vertices = {left, top, right, top, right, bottom, left, bottom};
		m_aCommands.Insert(rect);
	}
}
