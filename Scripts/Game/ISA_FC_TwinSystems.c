//! Optional two-channel propulsion and services for aircraft using the shared jet curves.
//! The owner of the flight simulation advances both sides against one fuel tank.
class ISA_FC_TwinSystems
{
	ref ISA_FC_State m_Left = new ISA_FC_State();
	ref ISA_FC_State m_Right = new ISA_FC_State();
	float m_fIdleRpm = 0.65;
	float m_fCabinFeet;
	bool m_bAutopilot;
	bool m_bManualSweep;
	protected static const int MANUAL_SWEEP = 1 << 31;
	protected bool m_bCabinReady;
	protected float m_fUnmetered;
	protected float m_fSplit; // left minus right, paired with the existing mean throttle

	protected int m_iOff;
	protected int m_iPower;
	protected int m_iLimitL = 10;
	protected int m_iLimitR = 10;
	protected static const int FEED_L = 1;
	protected static const int FEED_R = 2;
	protected static const int GEN_L = 4;
	protected static const int GEN_R = 8;
	protected static const int PUMP_L = 16;
	protected static const int PUMP_R = 32;
	protected static const int VENT = 64;

	void ISA_FC_TwinSystems(int power = ISA_VC_Power.MAIN)
	{
		m_iPower = power;
	}

	// The APU, where the cockpit has its switch (FC_APU): the engine cranks turn only on its air. It comes up to
	// speed on the battery and, as on the Hornet, switches itself off a minute after both engines run
	bool m_bApuFitted;
	protected bool m_bApuOn;
	protected float m_fApu;           // 0 stopped .. 1 at speed, READY
	protected float m_fBothRunning;   // [s] both engines running with the APU still on
	protected static const float APU_SPOOL = 10;
	protected static const float APU_LINGER = 60;
	// The throttles over their stop, from CUTOFF to IDLE (THR_IDLE): a cranked engine gets its fuel only there
	protected bool m_bIdle;

	bool ApuReady()
	{
		return m_fApu >= 1;
	}

	bool ApuRunning()
	{
		return m_fApu > 0;
	}

	//! Is this side running with its own lever forward of idle
	protected bool Pushed(ISA_FC_State side, float throttle, bool right)
	{
		return side.m_eEngine == ISA_FC_EEngineState.RUNNING && Throttle(throttle, right) >= 0.05;
	}

	//! The cockpit's throttle stop worked, one for both levers. Over it to IDLE; back from IDLE to CUTOFF, which breaks a
	//! start off or shuts the engines down, only with the lever of every running engine at idle
	//! \param throttle the mean of the two levers
	void Detent(ISA_FC_State state, float throttle)
	{
		// a running engine has its lever at IDLE however it was started
		bool running = m_Left.m_eEngine == ISA_FC_EEngineState.RUNNING || m_Right.m_eEngine == ISA_FC_EEngineState.RUNNING;
		if (!m_bIdle && !running)
		{
			m_bIdle = true;
			Combine(state);
			return;
		}
		if (Pushed(m_Left, throttle, false) || Pushed(m_Right, throttle, true))
			return;
		m_bIdle = false;
		m_bStartRight = false;
		m_bStopLeft = false;
		SetRun(state, m_Left, FEED_L, false);
		SetRun(state, m_Right, FEED_R, false);
		Combine(state);
	}

	bool MainPower(bool keyboardPower = false)
	{
		return keyboardPower || (m_iPower == ISA_VC_Power.MAIN && Generating());
	}

	bool Generating()
	{
		return Generator(false) || Generator(true);
	}

	bool Generator(bool right)
	{
		ISA_FC_State side = m_Left;
		int mask = GEN_L;
		if (right)
		{
			side = m_Right;
			mask = GEN_R;
		}
		// 70% of this engine's idle speed, including startup but not coast-down.
		return (m_iOff & mask) == 0 && side.m_eEngine != ISA_FC_EEngineState.OFF && side.m_fRpm >= m_fIdleRpm * 0.70;
	}

	bool BatteryPower()
	{
		return m_iPower > 0;
	}

	float Pressure(bool right)
	{
		if (right)
		{
			if (m_iOff & PUMP_R)
				return 0;
			return 3000 * ISA_FC_Math.Share(m_Right.m_fRpm, 0.1, 0.6);
		}
		if (m_iOff & PUMP_L)
			return 0;
		return 3000 * ISA_FC_Math.Share(m_Left.m_fRpm, 0.1, 0.6);
	}

	void Cabin(ISA_FC_State state, float sea, float dt)
	{
		float ambient = (state.m_vPosition[1] - sea) * 3.28084;
		bool sealedCabin = state.m_fCanopy < 0.02 && (m_iOff & VENT) == 0 && state.m_eEngine == ISA_FC_EEngineState.RUNNING;
		float goal = ambient;
		float rate = 1800;
		if (sealedCabin)
		{
			goal = Math.Min(ambient, 8000 + Math.Max(0, ambient - 23000) * 0.45);
			rate = 45;
		}
		if (m_bCabinReady)
			m_fCabinFeet = ISA_FC_Math.Approach(m_fCabinFeet, goal, rate * dt);
		else
			m_fCabinFeet = goal;
		m_bCabinReady = true;
	}

	protected void SetRun(ISA_FC_State state, ISA_FC_State side, int feed, bool run)
	{
		if ((m_iOff & feed) != 0 || state.m_bCrashed || state.m_fFuel <= 0)
			run = false;
		if (run == (side.m_eEngine != ISA_FC_EEngineState.OFF))
			return;
		if (run && m_iPower == 0)
			return;
		side.m_fFuel = state.m_fFuel;
		side.m_bCrashed = state.m_bCrashed;
		ISA_FC_Engine.Toggle(side);
		side.m_fFuelRate = 0;
	}

	protected bool m_bStartRight;
	protected bool m_bStopLeft;

	void SetKeyboardPower(ISA_FC_State state, bool enabled)
	{
		m_bStartRight = false;
		m_bStopLeft = false;
		m_iPower = ISA_VC_Power.OFF;
		if (enabled)
		{
			m_iPower = ISA_VC_Power.MAIN;
			m_iOff = 0;
		}
		else
		{
			SetRun(state, m_Left, FEED_L, false);
			SetRun(state, m_Right, FEED_R, false);
			m_bAutopilot = false;
			m_bIdle = false;
		}
		Combine(state);
	}

	void StartAtIdle(ISA_FC_State state)
	{
		if ((m_iOff & FEED_L) == 0)
			ISA_FC_Engine.StartAtIdle(m_Left, m_fIdleRpm);
		if ((m_iOff & FEED_R) == 0)
			ISA_FC_Engine.StartAtIdle(m_Right, m_fIdleRpm);
		m_bIdle = state.m_bDetent;
		Combine(state);
	}

	void ToggleBoth(ISA_FC_State state)
	{
		if (m_bStopLeft) return;
		m_bStartRight = false;
		if (m_Left.m_eEngine == ISA_FC_EEngineState.OFF && m_Right.m_eEngine == ISA_FC_EEngineState.OFF)
		{
			SetRun(state, m_Left, FEED_L, true);
			m_bStartRight = m_Left.m_eEngine == ISA_FC_EEngineState.STARTING && !(m_iOff & FEED_R);
		}
		else
		{
			m_bStopLeft = m_Left.m_eEngine == ISA_FC_EEngineState.RUNNING && m_Right.m_eEngine != ISA_FC_EEngineState.OFF;
			SetRun(state, m_Right, FEED_R, false);
			if (!m_bStopLeft) SetRun(state, m_Left, FEED_L, false);
		}
		Combine(state);
	}

	void Worked(ISA_FC_State state, string id, int value)
	{
		// without the APU's air the crank does nothing at all, not even to a pending automatic step
		if (id == "FC_CRANK" && m_bApuFitted && !ApuReady())
			return;
		// An explicit side command overrides any pending automatic step.
		if (id == "FC_ENGINE_L" || id == "FC_ENGINE_R" || (id == "FC_CRANK" && value != 1))
		{
			m_bStartRight = false;
			m_bStopLeft = false;
		}
		int mask;
		switch (id)
		{
			case "FC_CRANK":
				if (value == 0) SetRun(state, m_Left, FEED_L, true);
				if (value == 2) SetRun(state, m_Right, FEED_R, true);
				break;
			case "FC_APU":
				m_bApuOn = value > 0;
				m_fBothRunning = 0;
				break;
			case "FC_ENGINE_L": SetRun(state, m_Left, FEED_L, value > 0); break;
			case "FC_ENGINE_R": SetRun(state, m_Right, FEED_R, value > 0); break;
			case "FC_FEED_L": mask = FEED_L; break;
			case "FC_FEED_R": mask = FEED_R; break;
			case "FC_GEN_L": mask = GEN_L; break;
			case "FC_GEN_R": mask = GEN_R; break;
			case "FC_HYD_L": mask = PUMP_L; break;
			case "FC_HYD_R": mask = PUMP_R; break;
			case "FC_CABIN": mask = VENT; break;
			case "MAIN_PWR": m_iPower = Math.ClampInt(value, 0, 2); break;
			case "FC_LIMIT_L": m_iLimitL = Math.ClampInt(value, 0, 10); break;
			case "FC_LIMIT_R": m_iLimitR = Math.ClampInt(value, 0, 10); break;
			default: return;
		}
		if (value == 0)
			m_iOff |= mask;
		else
			m_iOff &= ~mask;
		if (m_iOff & FEED_L)
			SetRun(state, m_Left, FEED_L, false);
		if (m_iOff & FEED_R)
			SetRun(state, m_Right, FEED_R, false);
		Combine(state);
	}

	//! On taking the seat, use the actual running state and the previous pilot's settings.
	void Follow(ISA_FC_Switches switches)
	{
		switches.Follow("FC_ENGINE_L", m_Left.m_eEngine != ISA_FC_EEngineState.OFF);
		switches.Follow("FC_ENGINE_R", m_Right.m_eEngine != ISA_FC_EEngineState.OFF);
		switches.Follow("MAIN_PWR", m_iPower);
		switches.Follow("FC_FEED_L", (m_iOff & FEED_L) == 0);
		switches.Follow("FC_FEED_R", (m_iOff & FEED_R) == 0);
		switches.Follow("FC_GEN_L", (m_iOff & GEN_L) == 0);
		switches.Follow("FC_GEN_R", (m_iOff & GEN_R) == 0);
		switches.Follow("FC_HYD_L", (m_iOff & PUMP_L) == 0);
		switches.Follow("FC_HYD_R", (m_iOff & PUMP_R) == 0);
		switches.Follow("FC_CABIN", (m_iOff & VENT) == 0);
		switches.Follow("FC_LIMIT_L", m_iLimitL);
		switches.Follow("FC_LIMIT_R", m_iLimitR);
		if (m_bApuFitted)
			switches.Follow("FC_APU", m_bApuOn);
	}

	protected void Combine(ISA_FC_State state)
	{
		state.m_eEngine = Math.MaxInt(m_Left.m_eEngine, m_Right.m_eEngine);
		state.m_bThrottleIdle = m_bIdle || state.m_eEngine == ISA_FC_EEngineState.RUNNING;
		state.m_fRpm = Math.Max(m_Left.m_fRpm, m_Right.m_fRpm);
		state.m_fAfterburner = Math.Max(m_Left.m_fAfterburner, m_Right.m_fAfterburner);
		state.m_fNozzlePosition = Math.Max(m_Left.m_fNozzlePosition, m_Right.m_fNozzlePosition);
		state.m_fStartTimer = Math.Max(m_Left.m_fStartTimer, m_Right.m_fStartTimer);
		state.m_fThrust = m_Left.m_fThrust + m_Right.m_fThrust;
		state.m_fFuelRate = m_Left.m_fFuelRate + m_Right.m_fFuelRate;
	}

	void SetThrottles(ISA_FC_Inputs inputs, float left, float right)
	{
		left = Math.Clamp(left, 0, 1);
		right = Math.Clamp(right, 0, 1);
		inputs.m_fThrottle = (left + right) * 0.5;
		m_fSplit = left - right;
	}

	float Throttle(float mean, bool right)
	{
		if (right)
			return Math.Clamp(mean - m_fSplit * 0.5, 0, 1);
		return Math.Clamp(mean + m_fSplit * 0.5, 0, 1);
	}

	protected void StepSide(ISA_FC_JetEngine engine, ISA_FC_State state, ISA_FC_State side, ISA_FC_EngineData data,
		float lever, float density, float mach, float dt)
	{
		side.m_bCrashed = state.m_bCrashed;
		side.m_fFuel = state.m_fFuel;
		// with a throttle stop in the cockpit, a cranked engine waits at 20 % for the levers at IDLE
		side.m_bDetent = state.m_bDetent;
		side.m_bThrottleIdle = m_bIdle || side.m_eEngine == ISA_FC_EEngineState.RUNNING;
		if (side.m_eEngine == ISA_FC_EEngineState.STARTING && m_iPower == 0)
			ISA_FC_Engine.Toggle(side);
		side.m_fThrust = engine.Run(side, data, lever, density, mach, dt, 1);
	}

	float Step(ISA_FC_JetEngine engine, ISA_FC_State state, ISA_FC_EngineData data, float lever, float density, float mach, float dt)
	{
		Apu(dt);
		StepSide(engine, state, m_Left, data, Throttle(lever, false) * m_iLimitL * 0.1, density, mach, dt);
		StepSide(engine, state, m_Right, data, Throttle(lever, true) * m_iLimitR * 0.1, density, mach, dt);
		// Carry fractional losses smaller than the precision of a full tank between solver ticks.
		float before = state.m_fFuel;
		m_fUnmetered += (m_Left.m_fFuelRate + m_Right.m_fFuelRate) * dt;
		state.m_fFuel = Math.Max(0, before - m_fUnmetered);
		m_fUnmetered -= before - state.m_fFuel;
		if (state.m_fFuel <= 0)
		{
			m_fUnmetered = 0;
			SetRun(state, m_Left, FEED_L, false);
			SetRun(state, m_Right, FEED_R, false);
		}
		if (m_Left.m_eEngine == ISA_FC_EEngineState.OFF || m_Right.m_eEngine != ISA_FC_EEngineState.OFF)
		{
			m_bStartRight = false;
			m_bStopLeft = false;
		}
		if (m_bStartRight && m_Left.m_eEngine == ISA_FC_EEngineState.RUNNING && m_Left.m_fRpm >= data.m_fIdleRpm)
		{
			m_bStartRight = false;
			SetRun(state, m_Right, FEED_R, true);
		}
		// Below 1% the coasting turbine is treated as stopped.
		if (m_bStopLeft && m_Right.m_fRpm <= 0.01)
		{
			m_bStopLeft = false;
			SetRun(state, m_Left, FEED_L, false);
		}
		Combine(state);
		return state.m_fThrust;
	}

	protected void Apu(float dt)
	{
		if (!m_bApuFitted)
			return;
		if (m_bApuOn && BatteryPower())
			m_fApu = Math.Min(1, m_fApu + dt / APU_SPOOL);
		else
			m_fApu = Math.Max(0, m_fApu - dt / 4);
		if (m_bApuOn && m_Left.m_eEngine == ISA_FC_EEngineState.RUNNING && m_Right.m_eEngine == ISA_FC_EEngineState.RUNNING)
		{
			m_fBothRunning += dt;
			if (m_fBothRunning >= APU_LINGER)
				m_bApuOn = false;
		}
		else
			m_fBothRunning = 0;
	}

	// Switch settings and engine modes are kept separate from the base aircraft state flags.
	int Settings()
	{
		int ready = m_bCabinReady;
		int autopilot = m_bAutopilot;
		// Bits 23..30 encode a signed difference. Older snapshots have a common lever.
		int split = Math.Round(m_fSplit * 127);
		int sweepMode;
		if (m_bManualSweep) sweepMode = MANUAL_SWEEP;
		return sweepMode | m_iOff | (m_iPower << 7) | (m_iLimitL << 9) | (m_iLimitR << 13)
			| (m_Left.m_eEngine << 17) | (m_Right.m_eEngine << 19) | (ready << 21) | (autopilot << 22) | ((split & 255) << 23);
	}

	//! What a start stands at, for the next pilot and those who join: the throttle stop in bit 0, the APU's switch in
	//! bit 1, its speed in bits 2..9 and the seconds both engines have run with it in bits 10 and up
	int Starting()
	{
		int idle = m_bIdle;
		int apu = m_bApuOn;
		int speed = Math.Floor(Math.Clamp(m_fApu, 0, 1) * 255);
		int both = Math.Floor(Math.Clamp(m_fBothRunning, 0, APU_LINGER));
		return idle | (apu << 1) | (speed << 2) | (both << 10);
	}

	vector Channel(ISA_FC_State side)
	{
		return Vector(side.m_fRpm, side.m_fAfterburner, side.m_fStartTimer);
	}

	vector Instruments()
	{
		return Vector(m_fCabinFeet, m_Left.m_fFuelRate, m_Right.m_fFuelRate);
	}

	protected bool ValidChannel(vector channel)
	{
		return channel[0] >= 0 && channel[0] <= 1 && channel[1] >= 0 && channel[1] <= 1
			&& channel[2] >= 0 && channel[2] < 3600;
	}

	protected void Restore(ISA_FC_State side, int mode, vector channel, float flow)
	{
		side.m_eEngine = mode;
		side.m_fRpm = channel[0];
		side.m_fAfterburner = channel[1];
		side.m_fStartTimer = channel[2];
		side.m_fFuelRate = flow;
	}

	//! \param starting from Starting()
	bool Read(int settings, vector left, vector right, vector meters, int starting = 0)
	{
		int speed = (starting >> 2) & 255;
		int both = starting >> 10;
		if (starting < 0 || both > APU_LINGER)
			return false;
		int power = (settings >> 7) & 3;
		int limitL = (settings >> 9) & 15;
		int limitR = (settings >> 13) & 15;
		int modeL = (settings >> 17) & 3;
		int modeR = (settings >> 19) & 3;
		int split = (settings >> 23) & 255;
		if (split > 127) split -= 256;
		if (split == -128 || power > 2 || limitL > 10 || limitR > 10 || modeL > 2 || modeR > 2)
			return false;
		if (!ValidChannel(left) || !ValidChannel(right) || !(meters[0] >= -5000 && meters[0] <= 300000
			&& meters[1] >= 0 && meters[1] <= 1000 && meters[2] >= 0 && meters[2] <= 1000))
			return false;
		m_bIdle = (starting & 1) != 0;
		m_bApuOn = (starting & 2) != 0;
		m_fApu = speed / 255.0;
		m_fBothRunning = both;
		m_bStartRight = false;
		m_bStopLeft = false;
		m_bManualSweep = (settings & MANUAL_SWEEP) != 0;
		m_fSplit = split / 127.0;
		m_iOff = settings & 127;
		m_iPower = power;
		m_iLimitL = limitL;
		m_iLimitR = limitR;
		m_bCabinReady = (settings & (1 << 21)) != 0;
		m_bAutopilot = (settings & (1 << 22)) != 0;
		m_fCabinFeet = meters[0];
		m_fUnmetered = 0;
		Restore(m_Left, modeL, left, meters[1]);
		Restore(m_Right, modeR, right, meters[2]);
		return true;
	}
}
