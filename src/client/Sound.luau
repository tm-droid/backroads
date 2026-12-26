--!strict
--[[
Everything you hear. Three paths to the speakers:
  cab     things inside with you: switches, belts, the radio, the engine through the firewall
  world   things outside, muffled by the glass until a window or door is open
  other   other cars, placed in the world, through the same glass
Loudness of every recording was measured with tools/listen.py, so levels here are what reaches the ear.
Long sounds are two copies half a loop apart, each fading out before its seam, so nothing clicks.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Specs = require(Shared.Drive.Specs)
local Knock = require(script.Parent.Knock)
local Driver = require(script.Parent.Driver)
local Puddles = require(script.Parent.Puddles)
local Radio = require(script.Parent.Radio)
local Traffic = require(script.Parent.Traffic)
local View = require(script.Parent.View)
local Visuals = require(script.Parent.Visuals)

local Sound = {}
type Bed = {
	players: { AudioPlayer },
	from: number,
	long: number,
	rms: number,
	level: number,
	on: boolean,
}
type Clip = { id: number, from: number, to: number, level: number }

local cab: AudioFader
local world: AudioFader
local glass: AudioFilter
local tone: AudioEqualizer
local engineTone: AudioFilter
local meter: AudioAnalyzer

local function wire(from: Instance, to: Instance)
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance = from, to
	w.Parent = to
end
local function node(class: string, props: { [string]: any }?): any
	local o = Instance.new(class) :: any
	for k, v in props or {} do
		o[k] = v
	end
	o.Parent = SoundService
	return o
end

-- A long sound: from and to in seconds, rms as measured
local function bed(id: number, from: number, to: number, rms: number, bus: Instance): Bed
	local players = {}
	for i = 1, 2 do
		local p = node("AudioPlayer", {
			Asset = "rbxassetid://" .. id,
			Looping = true,
			PlaybackRegion = NumberRange.new(from, to),
			LoopRegion = NumberRange.new(from, to),
			Volume = 0,
		})
		wire(p, bus)
		players[i] = p
	end
	return { players = players, from = from, long = to - from, rms = rms, level = 0, on = false }
end

-- level: what reaches the bus. speed: how fast it plays
local function hold(b: Bed, level: number, speed: number, dt: number)
	b.level += (level - b.level) * (1 - math.exp(-14 * dt))
	local want = b.level > 0.0004
	if want ~= b.on then
		if want and not b.players[1].IsReady then
			return
		end
		b.on = want
		for i, p in b.players do
			if want then
				p.TimePosition = b.from + (i - 1) * b.long / 2
				p:Play()
			else
				p:Stop()
			end
		end
	end
	if not want then
		return
	end
	for _, p in b.players do
		local along = math.clamp((p.TimePosition - b.from) / b.long, 0, 1)
		p.Volume = math.min(10, b.level / b.rms * math.sin(math.pi * along))
		p.PlaybackSpeed = math.clamp(speed, 0.05, 20)
	end
end

local spare: { AudioPlayer } = {}
local function clip(c: Clip, level: number?, speed: number?, bus: Instance?)
	local to = bus or cab
	local p: AudioPlayer?
	for i, s in spare do
		if s:GetAttribute("Bus") == to.Name and s.Asset == "rbxassetid://" .. c.id then
			p = table.remove(spare, i)
			break
		end
	end
	local player = p
		or (function(): AudioPlayer
			local new = node("AudioPlayer", { Asset = "rbxassetid://" .. c.id })
			new:SetAttribute("Bus", to.Name)
			wire(new, to)
			return new
		end)()
	player.PlaybackRegion = NumberRange.new(c.from, c.to)
	player.Volume = c.level * (level or 1)
	player.PlaybackSpeed = speed or 1
	task.spawn(function()
		local t = os.clock()
		while not player.IsReady and os.clock() - t < 4 do
			task.wait()
		end
		player.TimePosition = c.from
		player:Play()
		task.wait((c.to - c.from) / player.PlaybackSpeed + 0.05)
		player:Stop()
		if #spare < 24 then
			table.insert(spare, player)
		else
			player:Destroy()
		end
	end)
end

local C: { [string]: Clip } = {
	tick = { id = 9113014662, from = 2.80, to = 2.95, level = 1.6 },
	tock = { id = 9113014662, from = 3.16, to = 3.30, level = 1.3 },
	switch = { id = 9120447719, from = 1.57, to = 1.95, level = 5 },
	key = { id = 9114525159, from = 0.40, to = 1.45, level = 0.7 },
	keyOut = { id = 9114525159, from = 4.55, to = 5.12, level = 0.6 },
	open = { id = 9112985462, from = 0.30, to = 0.86, level = 0.9 },
	shut = { id = 9112985462, from = 2.48, to = 2.95, level = 0.55 },
	lever = { id = 9112988102, from = 2.52, to = 2.84, level = 0.55 },
	leverIn = { id = 9112988102, from = 3.26, to = 3.74, level = 0.8 },
	brakeOn = { id = 9120446396, from = 0.48, to = 1.06, level = 0.9 },
	brakeOff = { id = 9120446396, from = 4.74, to = 5.32, level = 0.9 },
	wipe = { id = 9113012473, from = 7.50, to = 7.94, level = 0.55 },
	wipeBack = { id = 9113012473, from = 8.08, to = 8.54, level = 0.55 },
	belt = { id = 9125349519, from = 0.50, to = 2.62, level = 1.4 },
	buckle = { id = 9125349519, from = 4.84, to = 5.02, level = 1.2 },
	thunder = { id = 9120022060, from = 0, to = 7.6, level = 0.5 },
	dog = { id = 9112834397, from = 0, to = 5, level = 0.05 },
	dogAgain = { id = 9112834397, from = 5.05, to = 10.2, level = 0.05 },
	train = { id = 9120250015, from = 2.2, to = 10.2, level = 0.55 },
}
local STONES: { Clip } = {
	{ id = 9114658934, from = 1.60, to = 1.95, level = 0.5 },
	{ id = 9114658934, from = 5.12, to = 5.30, level = 0.4 },
	{ id = 9114658934, from = 5.34, to = 5.55, level = 0.4 },
	{ id = 9114658934, from = 5.70, to = 5.95, level = 0.4 },
	{ id = 9114658934, from = 6.88, to = 7.18, level = 0.5 },
}
-- The rpm at which the idle recording would be true: a four fires half as often as a V8
local AT_RPM =
	{ Sedan = 1500, Pickup = 750, Hatchback = 1650, Van = 1000, Bus = 2100, BoxTruck = 1900 }
local HORN = { Pickup = 0.86, Van = 0.9, Hatchback = 1.12, Bus = 0.7, BoxTruck = 0.76 }
local HARD = { Tarmac = true, Concrete = true }

local beds: { [string]: Bed } = {}
type Heard = { root: BasePart?, kind: string, feed: any, horn: boolean? }
local others: {
	[Heard]: {
		player: AudioPlayer,
		tyres: AudioPlayer,
		honk: AudioPlayer,
		emitter: AudioEmitter,
		parts: { Instance },
	},
} =
	{}
local was: { [string]: any } = {}
local lastCar: Visuals.Car? = nil
local stoneIn, thunderIn = 1, 30
local dogIn, trainIn = 50, 200
local random = Random.new()

function Sound.start()
	pcall(function()
		SoundService.DefaultListenerLocation = Enum.ListenerLocation.None
	end)
	local speakers = node("AudioDeviceOutput")
	local limit = node("AudioLimiter", { Name = "Safe" })
	wire(limit, speakers)
	meter = node("AudioAnalyzer", {})
	wire(limit, meter)
	cab, world = node("AudioFader", { Name = "Cab" }), node("AudioFader", { Name = "World" })
	glass = node(
		"AudioFilter",
		{ FilterType = Enum.AudioFilterType.Lowpass12dB, Q = 0.707, Frequency = 22000 }
	)
	tone = node("AudioEqualizer", {})
	engineTone = node(
		"AudioFilter",
		{ FilterType = Enum.AudioFilterType.Lowpass12dB, Q = 0.8, Frequency = 900 }
	)
	wire(cab, limit)
	wire(world, glass)
	wire(glass, tone)
	wire(tone, limit)
	wire(engineTone, cab)
	local ears = Instance.new("AudioListener")
	ears.Parent = workspace.CurrentCamera
	wire(ears, world)

	beds = {
		engine = bed(9125346606, 13.02, 15.48, 0.035, engineTone),
		crank = bed(9112932007, 5.9, 8.1, 0.13, cab),
		road = bed(9112905225, 1, 14, 0.030, world),
		splash = bed(9112905225, 3, 9, 0.030, cab),
		gravel = bed(9126157118, 9, 17.4, 0.033, world),
		wind = bed(9113286969, 20, 34, 0.0085, world),
		skid = bed(9120399191, 1.0, 4.4, 0.055, world),
		scrabble = bed(9119186021, 22.4, 33, 0.098, world),
		rain = bed(9112793875, 4, 60, 0.012, world),
		roof = bed(9118033647, 2, 24, 0.016, cab),
		horn = bed(9120447050, 2.60, 3.70, 0.027, world),
		chime = bed(9114525259, 1.2, 7.2, 0.035, cab),
		fan = bed(9120449900, 1, 9.5, 0.003, cab),
		birds = bed(9113444532, 2, 66, 0.0045, world),
		crickets = bed(9112764891, 2, 60, 0.01, world),
	}
	Radio.start(cab)
end

local function read(name: string): number
	return workspace:GetAttribute(name) or 0
end

-- True once each time a value changes, but not the first time it is seen
local function changed(name: string, value: any): boolean
	local before = was[name]
	was[name] = value
	return before ~= nil and before ~= value
end

local function hearOthers(mine: Visuals.Car?)
	local eye = workspace.CurrentCamera.CFrame.Position
	for car, o in others do
		local owned = (car :: any).model
		local there = if owned
			then Visuals.cars[owned] == (car :: any)
			else Traffic.cars[(car :: any).id] == (car :: any)
		if not there or car == mine or not car.root or o.emitter.Parent ~= car.root then
			for _, p in o.parts do
				p:Destroy()
			end
			others[car] = nil
		end
	end
	local list: { Heard } = {}
	for _, car in Visuals.cars do
		table.insert(list, car :: any)
	end
	for _, car in Traffic.cars do
		table.insert(list, car :: any)
	end
	for _, car in list do
		local root = car.root
		if not root or car == mine or (root.Position - eye).Magnitude > 420 then
			continue
		end
		local o = others[car]
		if not o then
			local emitter = Instance.new("AudioEmitter")
			emitter:SetDistanceAttenuation({
				[0] = 1,
				[12] = 1,
				[40] = 0.35,
				[120] = 0.09,
				[400] = 0,
			})
			emitter.Parent = root
			local soft = Instance.new("AudioFilter")
			soft.FilterType, soft.Frequency, soft.Parent =
				Enum.AudioFilterType.Lowpass12dB, 2600, root
			wire(soft, emitter)
			local function voice(id: number, from: number, to: number): AudioPlayer
				local p = Instance.new("AudioPlayer")
				p.Asset, p.Looping, p.Volume = "rbxassetid://" .. id, true, 0
				p.PlaybackRegion, p.LoopRegion =
					NumberRange.new(from, to), NumberRange.new(from, to)
				p.Parent = root
				wire(p, soft)
				return p
			end
			local engine, tyres = voice(9125346606, 13.02, 15.48), voice(9112905225, 1, 14)
			local honk = voice(9120447050, 2.60, 3.70)
			honk.Volume, honk.PlaybackSpeed = 1.6, HORN[car.kind] or 1
			o = {
				player = engine,
				tyres = tyres,
				emitter = emitter,
				honk = honk,
				parts = { emitter, soft, engine, tyres, honk } :: { Instance },
			}
			others[car] = o
		end
		local f = car.feed
		if f.running ~= o.player.IsPlaying then
			if f.running then
				o.player:Play()
				o.tyres:Play()
			else
				o.player:Stop()
				o.tyres:Stop()
			end
		end
		local share = f.rpm / (if Specs[car.kind] then Specs[car.kind].redline else 2800)
		if car.horn and not o.honk.IsPlaying then
			o.honk:Play()
		elseif not car.horn and o.honk.IsPlaying then
			o.honk:Stop()
		end
		o.player.PlaybackSpeed = math.max(0.3, f.rpm / (AT_RPM[car.kind] or 1000))
		o.player.Volume = 2.2 * (0.5 + 0.5 * f.throttle + share)
		o.tyres.Volume = math.min(3, math.abs(f.speed) / 9)
		o.tyres.PlaybackSpeed = 0.75 + math.abs(f.speed) / 60
	end
end

local function rideAlong(car: Visuals.Car, dt: number)
	local f, s = car.feed, car.cabin
	local spec = Specs[car.kind]
	local speed = math.abs(f.speed)
	local inside = View.inside
	-- How much of the outside gets in: the widest opening counts
	local gap = 0
	for i = 1, 4 do
		gap = math.max(gap, s.windows[i], if s.doors[i] then 1 else 0)
	end
	gap ^= 0.6
	if inside then
		glass.Frequency = 900 * (12000 / 900) ^ gap
		tone.LowGain, tone.MidGain, tone.HighGain = -3 + 2 * gap, -8 + 7 * gap, -20 + 17 * gap
	else
		glass.Frequency, tone.LowGain, tone.MidGain, tone.HighGain = 20000, 0, 0, 0
	end
	cab.Volume = if inside then 1 else 0.35

	-- Engine: louder and brighter with the throttle, a hollow note when you lift off
	local share = f.rpm / spec.redline
	local pull = if f.running then f.throttle else 0
	engineTone.Frequency = (if inside then 380 else 1100)
		+ f.rpm * 0.42
		+ pull * (if inside then 900 else 2200)
	local loud = if f.running then 0.016 + 0.030 * share + 0.034 * pull * (0.4 + share) else 0
	-- A muffler with a hole in it lets through both more noise and a harder one
	local hole = 1 - (car.model:GetAttribute("Exhaust") or 1)
	loud *= 1 + 0.9 * hole * hole
	engineTone.Frequency *= 1 + 0.8 * hole * hole
	hold(beds.engine, loud * (if inside then 1 else 2.4), f.rpm / (AT_RPM[car.kind] or 1000), dt)
	local trying = Driver.cranking and car == Driver.car
	local flat = car.model:GetAttribute("Flat") == true
	hold(
		beds.crank,
		if trying then (if flat then 0.02 else 0.05) else 0,
		if flat then 0.42 else 1,
		dt
	)

	-- Tyres and air
	local wet, snow = read("Wet"), read("Snow")
	local ground = car.chassis.surface[3]
	local hard = HARD[ground] == true
	local touch = if car.live and car.chassis.grounded == 0 then 0 else 1
	local roll = math.min(speed / 27, 1.4)
	hold(
		beds.road,
		if hard then touch * (0.075 + 0.05 * wet) * roll ^ 1.3 * (1 - 0.6 * snow) else 0,
		0.62 + 0.3 * roll + 0.2 * wet,
		dt
	)
	hold(
		beds.gravel,
		if hard then 0 else touch * 0.16 * math.min(1, speed / 12),
		0.7 + 0.35 * roll,
		dt
	)
	hold(beds.wind, 0.05 * roll ^ 2 * (1 + 1.5 * gap), 0.9 + 0.5 * roll, dt)
	local slip = 0
	for _, w in if car.live then car.chassis.state.wheels else {} do
		slip = math.max(slip, w.slip)
	end
	local slide = math.clamp((slip - 0.95) / 0.9, 0, 1) * math.min(1, speed / 4)
	hold(
		beds.skid,
		if hard then 0.13 * slide * (1 - 0.75 * wet) * (1 - snow) else 0,
		0.85 + 0.25 * slide,
		dt
	)
	hold(beds.scrabble, if hard then 0 else 0.12 * slide, 1, dt)
	if not hard and speed > 5 then
		stoneIn -= dt * speed / 12
		if stoneIn <= 0 then
			stoneIn = random:NextNumber(0.08, 0.7)
			clip(
				STONES[random:NextInteger(1, #STONES)],
				random:NextNumber(0.3, 1),
				random:NextNumber(0.85, 1.2)
			)
		end
	end
	-- Metal against metal: a deep thud, a crunch over it, and glass or trim rattling after a hard one
	if Knock.hard > 0.6 then
		local strong = math.min(Knock.hard / 9, 1)
		clip(C.shut, 0.25 + 0.75 * strong, 0.34 + random:NextNumber(0, 0.05))
		clip(C.shut, 0.15 + 0.55 * strong, 0.72 + random:NextNumber(0, 0.15))
		if strong > 0.35 then
			clip(C.shut, 0.4 * strong, 1.6 + random:NextNumber(0, 0.3))
		end
	end
	Knock.hard = 0
	-- A patch in the road: a dull thump through the floor, and a clunk from shocks that are done
	local chassis = car.chassis
	if chassis.thump > 4 then
		local tired = 1 - (car.model:GetAttribute("Springs") or 1)
		local strong = math.min(chassis.thump / 27, 1.2)
		clip(
			C.shut,
			0.10 * strong * (1 + 2 * tired),
			0.42 + 0.25 * tired + random:NextNumber(0, 0.06)
		)
	end
	chassis.thump = 0
	-- A puddle: a rush of water in the arches, gone in half a second
	Puddles.struck *= math.exp(-5.5 * dt)
	hold(
		beds.splash,
		if Puddles.struck > 0.03 then 0.16 * Puddles.struck else 0,
		1.7 + 0.5 * roll,
		dt
	)
	hold(beds.roof, if inside then 0.05 * read("Rain") else 0, 1, dt)
	local blow = if s.key == 2 then s.fan / 4 else 0
	hold(beds.fan, 0.0012 * blow + 0.0085 * blow ^ 1.6, 0.7 + 0.45 * blow, dt)
	hold(beds.horn, if Driver.horn and car == Driver.car then 0.14 else 0, HORN[car.kind] or 1, dt)

	-- Switches and doors, as they change
	if car ~= lastCar then
		lastCar = car
		was = {}
		clip(C.belt)
		task.delay(1.9, clip, C.buckle)
	end
	if changed("key", s.key) then
		clip(if s.key == 0 then C.keyOut else C.key)
	end
	for _, name in { "lights", "high", "hazard", "radio", "wipers", "dome" } do
		if changed(name, (s :: any)[name]) then
			clip(C.switch)
		end
	end
	if changed("indicator", s.indicator) then
		clip(C.switch, 0.8, 1.2)
	end
	local lit = (s.hazard or (s.indicator ~= 0 and s.key == 2)) and s.blink < 0.36
	if changed("lit", lit) then
		clip(if lit then C.tick else C.tock)
	end
	for i = 1, 4 do
		if changed("door" .. i, s.doors[i]) then
			clip(if s.doors[i] then C.open else C.shut)
		end
	end
	hold(beds.chime, if s.doors[1] and s.key > 0 and not f.running then 0.02 else 0, 1, dt)
	if changed("gear", f.gear) then
		clip(if f.gear == 0 then C.lever else C.leverIn, 0.7, random:NextNumber(0.95, 1.05))
	end
	if changed("handbrake", f.handbrake > 0.5) then
		clip(if f.handbrake > 0.5 then C.brakeOn else C.brakeOff)
	end
	local stage = if s.sweep <= 0 then 0 elseif s.sweep < 0.5 then 1 else 2
	if changed("wipe", stage) and stage > 0 and s.wipers > 0 then
		-- Dry glass squeaks, wet glass whispers
		clip(if stage == 1 then C.wipe else C.wipeBack, if read("Rain") > 0.1 then 0.5 else 0.9)
	end
	Radio.step(if s.key > 0 then s.radio else 0, s.volume)
end

function Sound.step(dt: number)
	local car = Driver.ride
	if car and car.ready then
		rideAlong(car, dt)
	else
		lastCar = nil
		glass.Frequency, tone.LowGain, tone.MidGain, tone.HighGain = 20000, 0, 0, 0
		for _, name in
			{
				"engine",
				"crank",
				"road",
				"gravel",
				"splash",
				"wind",
				"skid",
				"scrabble",
				"roof",
				"horn",
				"chime",
				"fan",
			}
		do
			hold(beds[name], 0, 1, dt)
		end
		Radio.step(0, 0)
	end
	hearOthers(car)
	-- The county itself
	local clock, rain, snow = read("Clock"), read("Rain"), read("Snowing")
	local day = math.clamp(math.min(clock - 5, 20 - clock), 0, 1)
	local calm = (1 - rain) * (1 - snow)
	hold(beds.rain, 0.045 * rain, 1, dt)
	hold(beds.birds, 0.010 * day * calm, 1, dt)
	hold(beds.crickets, 0.012 * (1 - day) * calm * (1 - read("Snow")), 1, dt)
	-- Far off: somebody's dog, and the freight line in the next valley
	if calm > 0.7 then
		dogIn, trainIn = dogIn - dt, trainIn - dt
		if dogIn <= 0 then
			dogIn = random:NextNumber(80, 260)
			local how = if random:NextNumber() < 0.5 then C.dog else C.dogAgain
			clip(how, random:NextNumber(0.4, 1), random:NextNumber(0.88, 1.08), world)
		end
		if trainIn <= 0 then
			trainIn = random:NextNumber(330, 700)
			clip(C.train, random:NextNumber(0.6, 1), random:NextNumber(0.94, 1), world)
		end
	end
	if rain > 0.8 then
		thunderIn -= dt
		if thunderIn <= 0 then
			thunderIn = random:NextNumber(35, 120)
			clip(C.thunder, random:NextNumber(0.25, 0.8), random:NextNumber(0.55, 0.8), world)
		end
	end
end

-- For tests: what is sounding now
function Sound.report(): string
	local text = {}
	for name, b in beds do
		if b.on then
			table.insert(
				text,
				("%s %.3f x%.2f%s"):format(
					name,
					b.level,
					b.players[1].PlaybackSpeed,
					if b.players[1].IsPlaying then "" else " NOT PLAYING"
				)
			)
		elseif not b.players[1].IsReady then
			table.insert(text, name .. " not loaded")
		end
	end
	table.sort(text)
	table.insert(text, 1, ("total rms %.3f peak %.3f"):format(meter.RmsLevel, meter.PeakLevel))
	return table.concat(text, ", ")
end

return Sound
