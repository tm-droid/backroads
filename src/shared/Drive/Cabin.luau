--!strict
-- Every switch in the cabin, as plain state. Client and server run the same code.
export type State = {
	key: number, -- 0 out, 1 accessories, 2 on
	lights: number, -- 0 off, 1 sidelights, 2 headlights
	high: boolean,
	indicator: number, -- -1 left, 0, 1 right
	hazard: boolean,
	wipers: number, -- 0 off, 1 now and then, 2 slow, 3 fast
	radio: number, -- 0 off, else the station
	volume: number,
	dome: boolean,
	fan: number, -- blower, 0 off to 4
	temp: number, -- 0 cold to 4 hot
	mode: number, -- where it blows: 0 screen, 1 face, 2 feet
	windows: { number }, -- 0 closed, 1 open: driver, passenger, rear left, rear right
	doors: { boolean },
	bonnet: boolean,
	boot: boolean,
	glovebox: boolean,
	rear: boolean, -- the sliding pane behind a pickup's seat
	visors: { boolean }, -- folded down: driver, passenger
	armed: boolean, -- the wheel has turned far enough for the indicator to cancel
	blink: number,
	sweep: number,
}
export type Action = { kind: string, index: number?, value: number? }

local Cabin = {}
Cabin.STATIONS = 4
Cabin.BLINK = 0.72 -- seconds for one on and off
Cabin.SWEEP = { 5.5, 1.35, 0.85 } -- seconds between wipes
Cabin.WIPE = { 1.1, 1.1, 0.8 } -- seconds a wipe takes

function Cabin.new(): State
	return {
		key = 0,
		lights = 0,
		high = false,
		indicator = 0,
		hazard = false,
		wipers = 0,
		radio = 0,
		volume = 0.5,
		dome = false,
		fan = 1,
		temp = 2,
		mode = 0,
		windows = { 0, 0, 0, 0 },
		doors = { false, false, false, false },
		bonnet = false,
		boot = false,
		glovebox = false,
		rear = false,
		visors = { false, false },
		armed = false,
		blink = 0,
		sweep = 0,
	}
end

local function whole(value: number?, low: number, high: number): number?
	if type(value) ~= "number" or value ~= value then
		return nil
	end
	return math.clamp(math.round(value), low, high)
end

-- Work one switch. Returns false and changes nothing if the request makes no sense.
function Cabin.apply(s: State, action: Action, speed: number): boolean
	local kind = action.kind
	if
		kind == "key"
		or kind == "lights"
		or kind == "wipers"
		or kind == "indicator"
		or kind == "radio"
		or kind == "fan"
		or kind == "temp"
		or kind == "mode"
	then
		local low = if kind == "indicator" then -1 else 0
		local high = if kind == "wipers"
			then 3
			elseif kind == "radio" then Cabin.STATIONS
			elseif kind == "indicator" then 1
			elseif kind == "fan" or kind == "temp" then 4
			else 2
		local v = whole(action.value, low, high)
		if v == nil then
			return false
		end
		if kind == "key" then
			s.key = v
		elseif kind == "lights" then
			s.lights = v
		elseif kind == "wipers" then
			s.wipers, s.sweep = v, if v == 0 then s.sweep else 0
		elseif kind == "radio" then
			s.radio = v
		elseif kind == "fan" then
			s.fan = v
		elseif kind == "temp" then
			s.temp = v
		elseif kind == "mode" then
			s.mode = v
		else
			s.indicator, s.armed, s.blink = if s.indicator == v then 0 else v, false, 0
		end
		return true
	elseif kind == "high" then
		s.high = not s.high
	elseif kind == "hazard" then
		s.hazard, s.blink = not s.hazard, 0
	elseif kind == "dome" then
		s.dome = not s.dome
	elseif kind == "glovebox" then
		s.glovebox = not s.glovebox
	elseif kind == "rear" then
		s.rear = not s.rear
	elseif kind == "visor" then
		local i = whole(action.index, 1, 2)
		if i == nil or i ~= action.index then
			return false
		end
		s.visors[i] = not s.visors[i]
	elseif kind == "volume" then
		if type(action.value) ~= "number" or action.value ~= action.value then
			return false
		end
		s.volume = math.clamp(action.value, 0, 1)
	elseif kind == "window" then
		local i = whole(action.index, 1, 4)
		if
			i == nil
			or i ~= action.index
			or type(action.value) ~= "number"
			or action.value ~= action.value
		then
			return false
		end
		s.windows[i] = math.clamp(action.value, 0, 1)
	elseif kind == "door" then
		local i = whole(action.index, 1, 4)
		if i == nil or i ~= action.index or (math.abs(speed) > 2 and not s.doors[i]) then
			return false
		end
		s.doors[i] = not s.doors[i]
	elseif kind == "bonnet" or kind == "boot" then
		if math.abs(speed) > 1 then
			return false
		end
		if kind == "bonnet" then
			s.bonnet = not s.bonnet
		else
			s.boot = not s.boot
		end
	else
		return false
	end
	return true
end

-- Time passing: blinkers, wipers, and the indicator cancelling itself after a turn.
function Cabin.step(s: State, steer: number, dt: number)
	s.blink = (s.blink + dt) % Cabin.BLINK
	if s.indicator ~= 0 then
		local turned = steer * s.indicator
		if turned > 0.22 then
			s.armed = true
		elseif s.armed and turned < 0.05 then
			s.indicator, s.armed = 0, false
		end
	end
	local on = s.wipers > 0 and s.key > 0
	if on then
		s.sweep = (s.sweep + dt) % Cabin.SWEEP[s.wipers]
	elseif s.sweep > 0 and s.key > 0 then
		s.sweep += dt -- finish the wipe and park
		if s.sweep >= Cabin.WIPE[1] then
			s.sweep = 0
		end
	end
end

-- 0 parked, 1 at the far end of the wipe.
function Cabin.wiper(s: State): number
	local time = Cabin.WIPE[math.max(s.wipers, 1)]
	return if s.sweep >= time then 0 else 0.5 - 0.5 * math.cos(2 * math.pi * s.sweep / time)
end

export type Lamps = {
	head: boolean,
	high: boolean,
	park: boolean,
	left: boolean,
	right: boolean,
	brake: boolean,
	reverse: boolean,
	dash: boolean,
	dome: boolean,
}
function Cabin.lamps(s: State, braking: boolean, gear: number): Lamps
	local lit = s.blink < Cabin.BLINK / 2
	local open = s.doors[1] or s.doors[2] or s.doors[3] or s.doors[4]
	return {
		head = s.lights == 2 and s.key == 2,
		high = s.lights == 2 and s.key == 2 and s.high,
		park = s.lights >= 1,
		left = lit and (s.hazard or (s.indicator == -1 and s.key == 2)),
		right = lit and (s.hazard or (s.indicator == 1 and s.key == 2)),
		brake = braking,
		reverse = gear == -1 and s.key == 2,
		dash = s.lights >= 1,
		dome = s.dome or open,
	}
end

return Cabin
