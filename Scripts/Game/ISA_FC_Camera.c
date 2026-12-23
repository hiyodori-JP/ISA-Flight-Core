class ISA_FC_CameraMouse
{
	static const float DEGREES_PER_COUNT = 2.2;

	static vector Delta(InputManager input)
	{
		float yaw = input.GetActionValue("ISA_FC_LookRight") - input.GetActionValue("ISA_FC_LookLeft");
		float pitch = input.GetActionValue("ISA_FC_LookUp") - input.GetActionValue("ISA_FC_LookDown");
		return Vector(yaw, pitch, 0);
	}

	static float Sensitivity(BaseContainer settings)
	{
		float sensitivity = 1;
		if (settings)
			settings.Get("m_fMouseSensitivity", sensitivity);
		return sensitivity;
	}
}

//! In the seat of an aircraft the head turns all the way round, to read what is behind. In the first person with the
//! mouse the view is turned here and nowhere else: the game's own head is held looking ahead, since a head turning
//! under the camera drags it about and the switches cannot be aimed at. With a gamepad the game's own look stays.
modded class CharacterCamera1stPersonVehicle
{
	protected static const float ISA_LEAN = 0.20;        // [m] the head comes aside, toward the way it looks: to reach the consoles behind
	protected static const float ISA_LEAN_FROM = 10;     // [deg] of turn where the head starts to come aside
	protected static const float ISA_LEAN_FULL = 110;    // [deg] and where it is all the way over
	protected static const float ISA_NOD = 0.11;         // [m] and forward over the lap when looking down
	protected static const float ISA_SHIFT_PER_COUNT = 0.004; // [m] head movement per mouse count
	protected static const float ISA_SHIFT_UP = 0.12;    // [m] maximum up or down head movement
	protected static const float ISA_ZOOM_STEP = 1.15;   // zoom factor per wheel notch
	protected static const float ISA_ZOOM_MOST = 5;
	// where the seated pilot's eye is from the cockpit's design eye
	protected static const float ISA_LOW = -0.063;   // the eye level with a third down the HUD's glass (2.66 to 2.915 m up)
	protected static const float ISA_BACK = 0;
	protected static const float ISA_REST_PITCH = 0;   // [deg] the view at rest: level, a third down the HUD
	protected float m_fIsaYaw;
	protected float m_fIsaPitch;
	protected float m_fIsaWide;                          // [deg] the widest the view has been: not zoomed
	protected vector m_aIsaSeat[4];                      // the pilot's body in the aircraft
	protected bool m_bIsaSeat;
	protected bool m_bIsaRear;
	protected vector m_aIsaTurn[3];                      // the way the view is turned, in the aircraft
	protected vector m_vIsaShift;                        // [m] head offset set with the mouse
	protected float m_fIsaZoom = 1;
	protected float m_fIsaWheelAt;                       // [s] time of the last wheel zoom

	override void OnActivate(ScriptedCameraItem pPrevCamera, ScriptedCameraItemResult pPrevCameraResult)
	{
		super.OnActivate(pPrevCamera, pPrevCameraResult);
		m_fIsaYaw = 0;
		m_fIsaPitch = ISA_REST_PITCH;
		m_fIsaWide = 0;
		m_bIsaSeat = false;
		m_bIsaRear = false;
		m_vIsaShift = vector.Zero;
		m_fIsaZoom = 1;
	}

	override void OnUpdate(float pDt, out ScriptedCameraItemResult pOutResult)
	{
		InputManager input = GetGame().GetInputManager();
		ISA_FC_AircraftComponent plane;
		if (!m_bCameraTransition && m_OwnerVehicle)
			plane = ISA_FC_AircraftComponent.Cast(m_OwnerVehicle.FindComponent(ISA_FC_AircraftComponent));
		bool observer = plane && plane.RearView(m_OwnerCharacter);
		if (m_bIsaRear != observer)
		{
			m_bIsaRear = observer;
			m_fIsaYaw = 0;
			m_fIsaPitch = ISA_REST_PITCH;
			m_fIsaZoom = 1;
			m_vIsaShift = vector.Zero;
		}
		bool ours = plane && input.IsUsingMouseAndKeyboard();
		if (observer && plane.GetData().m_Cockpit.m_vObserverEye == vector.Zero)
			ours = false;

		bool away = !ours || ISA_FC_CockpitMenu.CursorOut() || ISA_FC_PilotController.s_bSlewing || ISA_FC_InputGuard.IsBlocked();
		// before the game works out where its head and camera are
		if (ours)
			m_Input.SetLookAtAngles(vector.Zero);
		super.OnUpdate(pDt, pOutResult);
		if (!ours)
		{
			if (plane && !observer)
				IsaTell(plane, false, vector.Zero);
			else if (observer && plane.SoloRear())
			{
				// A gamepad keeps the native camera's look rotation, but the pilot's body is still in front.
				IsaSeat(plane);
				if (m_bIsaSeat)
				{
					vector rearEye = plane.GetData().m_Cockpit.m_vObserverEye + Vector(0, ISA_LOW, ISA_BACK);
					pOutResult.m_iDirectBone = -1;
					pOutResult.m_iDirectBoneMode = EDirectBoneMode.None;
					pOutResult.m_CameraTM[3] = IsaInSeat(rearEye - m_aIsaSeat[3]);
					IsaTell(plane, false, rearEye);
				}
			}
			return;
		}

		if (!away)
		{
			vector mouse = ISA_FC_CameraMouse.Delta(input);
			if (input.GetActionValue("ISA_FC_HeadMove") > 0.5)
			{
				// While the view control is held, the mouse shifts the head vertically and the wheel zooms.
				// The zoom persists on release. The view reset input resets both adjustments.
				float move = ISA_SHIFT_PER_COUNT * IsaSensitivity();
				// HeadMove supplies the modifier. The cockpit knob action requires its own key.
				float turned = input.GetActionValue("MouseWheel");
				float now = ISA_FC_Sensor.Now();
				if (turned != 0 && now - m_fIsaWheelAt > 0.04)
				{
					m_fIsaWheelAt = now;
					float notch = ISA_ZOOM_STEP;
					if (turned < 0)
						notch = 1 / ISA_ZOOM_STEP;
					m_fIsaZoom = Math.Clamp(m_fIsaZoom * notch, 1, ISA_ZOOM_MOST);
				}
				m_vIsaShift = Vector(0, Math.Clamp(m_vIsaShift[1] + mouse[1] * move, -ISA_SHIFT_UP, ISA_SHIFT_UP), 0);
			}
			else
			{
				float step = ISA_FC_CameraMouse.DEGREES_PER_COUNT * IsaSensitivity();
				m_fIsaYaw = Math.Clamp(m_fIsaYaw + mouse[0] * step, -180, 180);
				m_fIsaPitch = Math.Clamp(m_fIsaPitch + mouse[1] * step, -89, 89);
			}
			if (input.GetActionTriggered("ISA_FC_HeadReset"))
			{
				m_vIsaShift = vector.Zero;
				m_fIsaZoom = 1;
				m_fIsaYaw = 0;
				m_fIsaPitch = ISA_REST_PITCH;
			}
		}

		Math3D.AnglesToMatrix(Vector(m_fIsaYaw, m_fIsaPitch, 0), m_aIsaTurn);

		// the head comes aside as it turns, smoothly from a little off ahead
		float share = ISA_VC_Math.Share(Math.AbsFloat(m_fIsaYaw), ISA_LEAN_FROM, ISA_LEAN_FULL);
		share = share * share * (3 - 2 * share);
		float back = ISA_VC_Math.Share(Math.AbsFloat(m_fIsaYaw), 60, 150);
		float side = 1;
		if (m_fIsaYaw < 0)
			side = -1;
		// the head turns on the neck: looking down brings the eyes forward and a little lower
		float down = ISA_VC_Math.Share(-m_fIsaPitch, 20, 89);
		vector eye = vector.Zero;
		if (observer)
			eye = plane.GetData().m_Cockpit.m_vObserverEye;
		else if (plane.GetData().m_Cockpit)
			eye = plane.GetData().m_Cockpit.m_vEye;
		eye = eye + Vector(side * ISA_LEAN * share, ISA_LOW - 0.03 * down, ISA_BACK + 0.05 * back + ISA_NOD * down) + m_vIsaShift;

		// The game hangs the camera on a bone of the head, and the seated body sways, which would carry the view aside.
		// Hung on no bone, it is placed from the body's seat: the eye stays where the cockpit is built round it
		IsaSeat(plane);
		if (!m_bIsaSeat)
			return;
		pOutResult.m_iDirectBone = -1;
		pOutResult.m_iDirectBoneMode = EDirectBoneMode.None;
		pOutResult.m_fUseHeading = 0;
		for (int i = 0; i < 3; i++)
			pOutResult.m_CameraTM[i] = IsaInSeat(m_aIsaTurn[i]);
		pOutResult.m_CameraTM[3] = IsaInSeat(eye - m_aIsaSeat[3]);
		if (m_fIsaZoom > 1.001)
		{
			float half = Math.Atan2(Math.Tan(pOutResult.m_fFOV * 0.5 * Math.DEG2RAD), m_fIsaZoom) * Math.RAD2DEG;
			pOutResult.m_fFOV = half * 2;
		}
		if (!observer || plane.GetData().m_Cockpit.m_aObserverSwitches)
			IsaTell(plane, true, eye);
	}

	//! Where the body sits in the aircraft. As a child of it that is known at every moment; otherwise it is taken
	//! while standing, when the two are surely of the same instant
	protected void IsaSeat(ISA_FC_AircraftComponent plane)
	{
		if (!m_OwnerCharacter)
			return;
		if (m_OwnerCharacter.GetParent() == m_OwnerVehicle)
		{
			m_OwnerCharacter.GetLocalTransform(m_aIsaSeat);
		}
		else if (!m_bIsaSeat || plane.GetState().m_vVelocity.LengthSq() < 0.25)
		{
			vector body[4];
			m_OwnerCharacter.GetWorldTransform(body);
			for (int i = 0; i < 3; i++)
				m_aIsaSeat[i] = m_OwnerVehicle.VectorToLocal(body[i]);
			m_aIsaSeat[3] = m_OwnerVehicle.CoordToLocal(body[3]);
		}
		if (!m_bIsaSeat)
			PrintFormat("[ISA_FC] seat at %1, ahead %2, child %3", m_aIsaSeat[3], m_aIsaSeat[2],
				m_OwnerCharacter.GetParent() == m_OwnerVehicle);
		m_bIsaSeat = true;
	}

	//! A direction in the aircraft, as the body sees it
	protected vector IsaInSeat(vector way)
	{
		return Vector(vector.Dot(way, m_aIsaSeat[0]), vector.Dot(way, m_aIsaSeat[1]), vector.Dot(way, m_aIsaSeat[2]));
	}

	IEntity IsaHudCameraInAircraft(vector cameraInCharacter[4], out vector cameraInAircraft[4])
	{
		if (m_bCameraTransition || !m_OwnerCharacter || !m_OwnerVehicle || m_OwnerVehicle != ISA_FC_PilotController.s_EyeIn)
			return null;
		if (m_OwnerCharacter.GetParent() == m_OwnerVehicle)
		{
			vector seat[4];
			m_OwnerCharacter.GetLocalTransform(seat);
			Math3D.MatrixMultiply4(seat, cameraInCharacter, cameraInAircraft);
		}
		else
		{
			if (!m_bIsaSeat)
				return null;
			Math3D.MatrixMultiply4(m_aIsaSeat, cameraInCharacter, cameraInAircraft);
		}
		return m_OwnerVehicle;
	}

	//! Where the eye is in the aircraft, for those who draw on the screen over it
	protected void IsaTell(ISA_FC_AircraftComponent plane, bool own, vector eye)
	{
		if (!own && eye == vector.Zero && plane.GetData() && plane.GetData().m_Cockpit)
			eye = plane.GetData().m_Cockpit.m_vEye + Vector(0, ISA_LOW, ISA_BACK);
		ISA_FC_PilotController.s_bLook = own;
		ISA_FC_PilotController.s_vLookRight = m_aIsaTurn[0];
		ISA_FC_PilotController.s_vLookUp = m_aIsaTurn[1];
		ISA_FC_PilotController.s_vLookAhead = m_aIsaTurn[2];
		ISA_FC_PilotController.s_EyeIn = m_OwnerVehicle;
		ISA_FC_PilotController.s_vEyeThere = eye;
		ISA_FC_PilotController.s_fEyeTold = ISA_FC_Sensor.Now();
	}

	//! The mouse sensitivity of the game's settings, and slower when zoomed in by as much as the settings ask
	protected float IsaSensitivity()
	{
		BaseContainer settings = GetGame().GetGameUserSettings().GetModule("SCR_AimSensitivitySettings");
		float sensitivity = ISA_FC_CameraMouse.Sensitivity(settings);
		float curve = 1;
		if (settings)
			settings.Get("m_fFOVInputCurveMouse", curve);
		CameraBase camera = GetGame().GetCameraManager().CurrentCamera();
		if (!camera)
			return sensitivity;
		float now = camera.GetVerticalFOV();
		m_fIsaWide = Math.Max(m_fIsaWide, now);
		if (m_fIsaWide > 1)
			sensitivity *= Math.Lerp(1, Math.Clamp(now / m_fIsaWide, 0.1, 1), Math.Clamp(curve, 0, 1));
		return sensitivity;
	}
}

class ISA_FC_HudCameraSample
{
	IEntity m_Aircraft;
	vector m_aLocal[4];
	vector m_aWorld[4];

	//! Accept the local eye and axes only when they belong to the camera pose used by the projector.
	bool Read(IEntity aircraft, vector view[4], out vector localView[4])
	{
		if (aircraft != m_Aircraft || vector.DistanceSq(view[3], m_aWorld[3]) > 0.0001)
			return false;
		for (int i = 0; i < 3; i++)
		{
			if (vector.DistanceSq(view[i], m_aWorld[i]) > 0.000001)
				return false;
		}
		for (int i = 0; i < 4; i++)
			localView[i] = m_aLocal[i];
		return true;
	}
}

modded class SCR_CharacterCameraHandlerComponent
{
	protected ref ISA_FC_HudCameraSample m_IsaHudCurrent = new ISA_FC_HudCameraSample();
	protected ref ISA_FC_HudCameraSample m_IsaHudPrevious = new ISA_FC_HudCameraSample();

	override void OnAfterCameraUpdate(float pDt, bool pIsKeyframe, inout vector transformMS[4], inout vector transformWS[4])
	{
		super.OnAfterCameraUpdate(pDt, pIsKeyframe, transformMS, transformWS);
		CharacterCamera1stPersonVehicle camera = CharacterCamera1stPersonVehicle.Cast(GetCurrentCamera());
		if (!camera)
		{
			m_IsaHudCurrent.m_Aircraft = null;
			m_IsaHudPrevious.m_Aircraft = null;
			return;
		}
		// Post-frame can see either camera update, depending on when the world publishes the new pose.
		ISA_FC_HudCameraSample previous = m_IsaHudPrevious;
		m_IsaHudPrevious = m_IsaHudCurrent;
		m_IsaHudCurrent = previous;
		m_IsaHudCurrent.m_Aircraft = camera.IsaHudCameraInAircraft(transformMS, m_IsaHudCurrent.m_aLocal);
		if (!m_IsaHudCurrent.m_Aircraft)
			return;
		for (int i = 0; i < 4; i++)
			m_IsaHudCurrent.m_aWorld[i] = transformWS[i];
	}

	bool IsaHudCameraView(IEntity aircraft, vector view[4], out vector localView[4])
	{
		return m_IsaHudCurrent.Read(aircraft, view, localView) || m_IsaHudPrevious.Read(aircraft, view, localView);
	}
}

//! The aircraft's attitude carries the chase camera and its local freelook orbit.
modded class CharacterCamera3rdPersonVehicle
{
	protected bool m_bIsaAircraftView;
	protected bool m_bIsaOrbitHeld;
	protected bool m_bIsaOrbitReleased;
	protected vector m_vIsaOrbitAngles;
	protected float m_fIsaChaseRollFollow;
	protected bool m_bIsaChaseRollReady;
	protected vector m_vIsaChaseForward;
	protected vector m_vIsaChaseUp;

	override void InitCameraData()
	{
		super.InitCameraData();
		m_bIsaAircraftView = false;
		m_bIsaOrbitHeld = false;
		m_bIsaOrbitReleased = false;
		m_bIsaChaseRollReady = false;
		m_fIsaChaseRollFollow = 0;
		if (!m_OwnerVehicle || CharacterCamera3rdPersonTurret.Cast(this))
			return;

		ISA_FC_AircraftComponent plane = ISA_FC_AircraftComponent.Cast(m_OwnerVehicle.FindComponent(ISA_FC_AircraftComponent));
		if (!plane || !plane.GetData())
			return;

		m_bIsaAircraftView = true;
		m_fIsaChaseRollFollow = Math.Clamp(plane.GetData().m_fChaseRollFollow, 0, 1);
		if (m_fIsaChaseRollFollow > 0)
			m_bUseNoParent = false;
	}

	override void OnActivate(ScriptedCameraItem pPrevCamera, ScriptedCameraItemResult pPrevCameraResult)
	{
		bool fromCockpit = m_Input && CharacterCamera1stPersonVehicle.Cast(pPrevCamera);
		vector look;
		if (fromCockpit)
			look = m_Input.GetLookAtAngles();

		super.OnActivate(pPrevCamera, pPrevCameraResult);
		// The orbit starts from the aircraft axes, so discard the native seat heading correction.
		if (fromCockpit && m_fIsaChaseRollFollow > 0)
			m_Input.SetLookAtAngles(look);
	}

	override void OnUpdate(float pDt, out ScriptedCameraItemResult pOutResult)
	{
		if (m_bIsaAircraftView)
			IsaUpdateOrbit();
		super.OnUpdate(pDt, pOutResult);
		if (m_fIsaChaseRollFollow <= 0 || !m_OwnerVehicle || !m_OwnerCharacter)
			return;

		vector aircraft[4], seat[4];
		m_OwnerVehicle.GetWorldTransform(aircraft);
		m_OwnerCharacter.GetWorldTransform(seat);

		float focus;
		if (m_CharacterCameraHandler)
			focus = m_CharacterCameraHandler.GetFocusMode();

		// Keep the native pivot and aimpoint. Measure the camera height along the aircraft's up axis.
		float height = m_fHeight + focus;
		float nativeHeight = height;
		if (pOutResult.m_bAllowCollisionSolver)
			nativeHeight = height * aircraft[1][1];

		vector offset = aircraft[1].InvMultiply3(seat) * height;
		offset = offset - Vector(0, nativeHeight, 0);
		pOutResult.m_CameraTM[3] = pOutResult.m_CameraTM[3] + offset;

		// Reuse the orbit angles and native angular lag, with elevation and focus in aircraft space.
		CalculateLookAngles(vector.Zero, vector.Zero, pOutResult);
		float tilt = m_fAngleThirdPerson;
		if (focus > 0)
		{
			float pitch = (m_fUpDownAngleCurrent + m_fInertiaAngle) * Math.DEG2RAD - tilt;
			tilt = tilt + pitch * 0.65 * focus;
		}
		vector pivot = pOutResult.m_CameraTM[3];
		SCR_Math3D.RotateAround(pOutResult.m_CameraTM, pivot, pOutResult.m_CameraTM[0], tilt, pOutResult.m_CameraTM);

		if (m_fIsaChaseRollFollow < 1)
			IsaSmoothChaseRoll(pDt, aircraft);

		// CameraTM uses the character's model space. Compose the aircraft and orbit bases before converting.
		pOutResult.m_fPositionModelSpace = 1;
		for (int i = 0; i < 3; i++)
		{
			vector axis = pOutResult.m_CameraTM[i].Multiply3(aircraft);
			pOutResult.m_CameraTM[i] = axis.InvMultiply3(seat);
		}
	}

	protected void IsaUpdateOrbit()
	{
		InputManager input = GetGame().GetInputManager();
		bool look = input.GetActionValue("Freelook") > 0.5 || input.GetActionValue("ISA_FC_HeadMove") > 0.5;
		bool held = input.IsUsingMouseAndKeyboard() && look
			&& !ISA_FC_CockpitMenu.CursorOut() && !ISA_FC_PilotController.s_bSlewing && !ISA_FC_InputGuard.IsBlocked();
		m_bIsaOrbitReleased = m_bIsaOrbitHeld && !held;
		if (m_bIsaOrbitReleased)
			m_Input.SetLookAtAngles(vector.Zero);
		if (held)
		{
			if (!m_bIsaOrbitHeld)
				m_vIsaOrbitAngles = Vector(m_fLeftRightAngle, m_fUpDownAngleCurrent, 0);
			if (!input.IsContextActive("ISA_FC_FlightContext") && !input.IsContextActive("ISA_FC_ObserverContext"))
				input.ActivateContext("ISA_FC_FreelookMouseContext");
			vector mouse = ISA_FC_CameraMouse.Delta(input);
			BaseContainer settings = GetGame().GetGameUserSettings().GetModule("SCR_AimSensitivitySettings");
			float step = ISA_FC_CameraMouse.DEGREES_PER_COUNT * ISA_FC_CameraMouse.Sensitivity(settings);
			if (mouse[0] != 0)
				m_vIsaOrbitAngles[0] = SCR_Math.FixAngle(m_vIsaOrbitAngles[0] + mouse[0] * step, 180);
			if (mouse[1] != 0)
				m_vIsaOrbitAngles[1] = Math.Clamp(m_vIsaOrbitAngles[1] + mouse[1] * step, CONST_UD_MIN, CONST_UD_MAX);
		}
		m_bIsaOrbitHeld = held;
	}

	override float UpdateUDAngle(out float pAngle, float pMin, float pMax, float pDt)
	{
		if (m_bIsaAircraftView && (m_bIsaOrbitHeld || m_bIsaOrbitReleased))
		{
			pAngle = 0;
			if (m_bIsaOrbitHeld)
				pAngle = Math.Clamp(m_vIsaOrbitAngles[1], pMin, pMax);
			return pAngle;
		}
		return super.UpdateUDAngle(pAngle, pMin, pMax, pDt);
	}

	override float UpdateLRAngle(float pAngle, float pMin, float pMax, float pDt)
	{
		if (m_bIsaAircraftView && m_bIsaOrbitHeld)
			return m_vIsaOrbitAngles[0];
		if (m_bIsaAircraftView && m_bIsaOrbitReleased)
			return 0;
		return super.UpdateLRAngle(pAngle, pMin, pMax, pDt);
	}

	protected void IsaSmoothChaseRoll(float dt, inout vector aircraft[4])
	{
		vector forward = aircraft[2];
		float alignment = vector.Dot(m_vIsaChaseForward, forward);
		if (m_bIsaChaseRollReady && alignment > -0.999)
		{
			// Carry the previous up through the shortest rotation between the two forward axes.
			// This preserves pitch and yaw changes immediately and leaves only bank to smooth.
			float correction = vector.Dot(m_vIsaChaseUp, forward) / (1 + alignment);
			vector up = m_vIsaChaseUp - (m_vIsaChaseForward + forward) * correction;
			up.Normalize();
			vector right = ISA_FC_Math.Cross(up, forward);
			float sine = vector.Dot(aircraft[1], right);
			float cosine = vector.Dot(aircraft[1], up);
			float blend = 1 - Math.Pow(1 - m_fIsaChaseRollFollow, Math.Max(0, dt) * 60);
			float step = Math.Atan2(sine, cosine) * blend;
			aircraft[1] = up * Math.Cos(step) + right * Math.Sin(step);
			aircraft[0] = ISA_FC_Math.Cross(aircraft[1], forward);
		}
		m_vIsaChaseForward = forward;
		m_vIsaChaseUp = aircraft[1];
		m_bIsaChaseRollReady = true;
	}
}
