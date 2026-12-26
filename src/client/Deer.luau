--!strict
-- White-tailed deer beside the country roads from dusk to breakfast time. Where a herd stands and what it does in still
-- moments follows from the clock, so everybody sees the same one; how it takes fright is each player's own. A car coming
-- on makes them lift their heads, then they are off with their tails up, sometimes across the road.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local County = require(Shared.County)
local Rng = require(Shared.County.Rng)
local Roads = require(Shared.County.Roads)
local Terrain = require(Shared.County.Terrain)
local Body = require(script.Parent.Body)
local Driver = require(script.Parent.Driver)
local Poses = require(script.Parent.DeerPoses)

local Deer = {}
Deer.always = false -- for the test tools: out at any hour
local STUD = 0.28
local SEEN = 520 -- studs
local EVERY = 560 -- studs of road to each place they come to
local SLOT = 600 -- seconds that a herd stays about
local WARY, AFRAID = 230, 120 -- studs from a moving car
local RUN = 12.5 / STUD
local WALK, STRIDE = 0.75 / STUD, 0.64 / STUD -- at this stride the feet do not slide
local BUCK = 1.13 -- how much bigger he is
-- Ears turn about their own length
local EARS = {
	LeftEar = Vector3.new(-0.662, 0.743, 0.1).Unit,
	RightEar = Vector3.new(0.662, 0.743, 0.1).Unit,
}
local ORDER = {
	"Neck",
	"Head",
	"LeftEar",
	"RightEar",
	"Tail",
	"LeftFore",
	"LeftForeLow",
	"LeftForeFoot",
	"RightFore",
	"RightForeLow",
	"RightForeFoot",
	"LeftHind",
	"LeftHindLow",
	"LeftHindFoot",
	"RightHind",
	"RightHindLow",
	"RightHindFoot",
}
local rad, sin, cos, max = math.rad, math.sin, math.cos, math.max
local HIP = 0.7 / STUD -- the body leans about this height

type Animal = {
	at: Vector3,
	way: Vector3,
	body: Body.Body?,
	making: boolean,
	eyes: { BasePart },
	mood: string, -- "graze", "watch" or "run"
	since: number,
	goal: Vector3,
	seed: number,
	head: number, -- 0 grazing, 1 up
	step: number, -- 0 standing, 1 walking
	trod: number, -- rounds of the walk done
	size: number,
	gone: boolean,
}
type Place = { road: any, s: number, side: number, off: number, id: number }
type Herd = { slot: number, animals: { Animal }, across: boolean }
local places: { Place } = {}
local herds: { [Place]: Herd } = {}
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local function plan()
	local county = County.load()
	for r, road in county.roads do
		if road.drive or string.sub(road.id, 1, 4) == "ramp" then
			continue
		end
		for s = 300, road.len - 300, EVERY do
			local id = r * 1000 + s // EVERY
			local at = s + 500 * Rng.even(id, 0, 1)
			if at > road.len - 200 or Roads.class(road, at).walk > 0 then
				continue
			end
			local side = if Rng.even(id, 0, 2) < 0.5 then -1 else 1
			local off = 45 + 45 * Rng.even(id, 0, 3)
			local x, z = Roads.point(road, at, side * off)
			-- Not in somebody's yard
			local free = true
			for _, site in county.sites do
				if (site.stop.x - x) ^ 2 + (site.stop.z - z) ^ 2 < 210 ^ 2 then
					free = false
					break
				end
			end
			if free then
				table.insert(places, { road = road, s = at, side = side, off = off, id = id })
			end
		end
	end
end

-- The share of places with deer at an hour
local function share(hour: number): number
	if Deer.always then
		return 1
	end
	if hour > 17 and hour < 20.5 or hour > 4.8 and hour < 7.8 then
		return 0.55
	end
	return if hour >= 20.5 or hour <= 4.8 then 0.28 else 0
end

local function arrive(place: Place, slot: number): Herd
	local herd: Herd = {
		slot = slot,
		animals = {},
		across = Rng.even(place.id, slot, 7) < 0.35,
	}
	for i = 1, 1 + math.floor(3.6 * Rng.even(place.id, slot, 4)) do
		local a, b = Rng.even(place.id, slot, 10 + i), Rng.even(place.id, slot, 20 + i)
		local x, z = Roads.point(
			place.road,
			place.s + (a - 0.5) * 70 + i * 9,
			place.side * (place.off + (b - 0.4) * 34)
		)
		local turn = Rng.even(place.id, slot, 30 + i) * 2 * math.pi
		table.insert(
			herd.animals,
			{
				at = Vector3.new(x, 0, z),
				way = Vector3.new(sin(turn), 0, cos(turn)),
				making = false,
				eyes = {},
				mood = "graze",
				since = 0,
				goal = Vector3.zero,
				seed = place.id * 7 + i,
				head = 0,
				step = 0,
				trod = 0,
				size = 1,
				gone = false,
			} :: Animal
		)
	end
	return herd
end

local function leave(herd: Herd)
	for _, a in herd.animals do
		a.gone = true
		if a.body then
			a.body.model:Destroy()
			a.body = nil
		end
	end
end

local function build(a: Animal, buck: boolean)
	a.making, a.size = true, if buck then BUCK else 1
	task.spawn(function()
		local body = Body.load(if buck then "DeerBuck" else "DeerDoe", ORDER)
		if a.gone and body then
			body.model:Destroy()
		elseif body then
			for _, p in body.parts do
				if p.Name == "DeerEye" then
					table.insert(a.eyes, p)
				end
			end
			a.body = body
		end
	end)
end

local turns: { [string]: CFrame } = {}
local now: { [string]: number } = {}
local function set(pose: Poses.Pose, share: number)
	for _, name in ORDER do
		now[name] = (now[name] or 0) + (pose[name] or 0) * share
	end
	now.lean = (now.lean or 0) + pose.lean * share
	now.high = (now.high or 0) + pose.high * share
end
local function cycle(list: { Poses.Pose }, phase: number, share: number)
	local at = phase % 1 * #list
	local i, t = math.floor(at), at % 1
	set(list[i + 1], (1 - t) * share)
	set(list[(i + 1) % #list + 1], t * share)
end
-- Turns the sum into joints, with a sideways turn for the head and the ears
local function done(head: number, left: number, right: number)
	for _, name in ORDER do
		local axis = EARS[name]
		turns[name] = if axis
			then CFrame.fromAxisAngle(
				axis,
				rad(now[name] + (if name == "LeftEar" then left else right))
			)
			else CFrame.Angles(rad(now[name]), if name == "Head" then rad(head) else 0, 0)
	end
end
-- Standing, from grazing (up 0) to on guard (up 1)
local function stand(a: Animal, time: number)
	local up = a.head
	table.clear(now)
	set(Poses.graze, (1 - up) * (1 - a.step))
	set(Poses.stand, up * (1 - a.step))
	cycle(Poses.walk, a.trod, a.step)
	now.Neck -= 45 * (1 - up) * a.step -- the head stays low on the way
	local crop = sin(time * 2.3 + a.seed) * (1 - up)
	now.Neck += 2 * crop
	now.Head += 4 * crop
	now.Tail += -16 * max(0, sin(time * 0.9 + a.seed)) ^ 8
	done(
		up * 14 * sin(time * 0.4 + a.seed),
		24 * max(0, sin(time * 1.7 + a.seed * 3)) ^ 12,
		-24 * max(0, sin(time * 1.3 + a.seed * 5)) ^ 12
	)
end
local function ground(at: Vector3): number?
	local hit =
		workspace:Raycast(Vector3.new(at.X, at.Y + 14, at.Z), Vector3.new(0, -60, 0), params)
	return hit and hit.Position.Y
end

local function away(place: Place, herd: Herd, a: Animal, car: Vector3)
	a.mood, a.since = "run", 0
	local _, _, hx, hz = Roads.at(place.road, place.s)
	local out = Vector3.new(-hz, 0, hx) -- to the right of the road
	local x, z = Roads.point(place.road, place.s, 0)
	local middle = Vector3.new(x, 0, z)
	local mine = math.sign((a.at - middle):Dot(out))
	local along = Vector3.new(hx, 0, hz)
	-- Onwards from the car, so that they cut across ahead of it
	local from = math.sign((a.at - car):Dot(along))
	local over = herd.across and a == herd.animals[1]
	a.goal = (out * mine * (if over then -1 else 1) + along * from * (if over then 0.55 else 0.35)).Unit
end

-- For the test tools: the nearest place they come to, and the herd's moods
function Deer.nearest(): (any, number, number)
	local eye = workspace.CurrentCamera.CFrame.Position
	local best, found = math.huge, places[1]
	for _, p in places do
		local x, z = Roads.point(p.road, p.s, 0)
		local d = (x - eye.X) ^ 2 + (z - eye.Z) ^ 2
		if d < best then
			best, found = d, p
		end
	end
	return found.road.id, found.s, found.side
end
-- For the test tools: the nearest animal that can be seen
function Deer.first(): (Vector3?, Vector3?, string?)
	local eye = workspace.CurrentCamera.CFrame.Position
	local best: Animal?, close = nil, math.huge
	for _, herd in herds do
		for _, a in herd.animals do
			local far = (a.at - eye).Magnitude
			if a.body and far < close then
				best, close = a, far
			end
		end
	end
	if best then
		return best.at, best.way, best.mood
	end
	return nil, nil, nil
end
function Deer.report(): string
	local rows = {}
	for place, herd in herds do
		for _, a in herd.animals do
			local off = (a.at - workspace.CurrentCamera.CFrame.Position).Magnitude
			table.insert(
				rows,
				`{place.road.id}@{math.floor(place.s)} {a.mood} {math.floor(off)} studs{if a.body
					then ""
					else " unseen"}`
			)
		end
	end
	return `{#places} places; ` .. table.concat(rows, ", ")
end

function Deer.step(dt: number)
	if #places == 0 then
		plan()
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	local time = workspace:GetServerTimeNow() % 864000
	local hour = workspace:GetAttribute("Clock") or 12
	local much = share(hour)
	local car = Driver.ride
	local speed = if car then math.abs(car.feed.speed) else 0
	local lamps = car ~= nil and (car.lit.LampHead or car.lit.LampHigh)
	params.FilterDescendantsInstances = { workspace.CurrentCamera, car and car.model :: any }
	for _, place in places do
		local x, z = Roads.point(place.road, place.s, 0)
		local near = (x - eye.X) ^ 2 + (z - eye.Z) ^ 2 < SEEN * SEEN
		local slot = math.floor(time / SLOT + place.id * 0.37)
		local herd = herds[place]
		if herd and (not near or herd.slot ~= slot and herd.animals[1].mood == "run") then
			leave(herd)
			herds[place] = nil
			continue
		end
		if not herd then
			if near and Rng.even(place.id, slot, 5) < much then
				herds[place] = arrive(place, slot)
			end
			continue
		end
		for i, a in herd.animals do
			if a.gone then
				continue
			end
			if not a.body then
				if not a.making then
					build(a, i == 1 and Rng.even(place.id, slot, 6) < 0.4)
				end
				continue
			end
			local off = if car
				then (car.root.Position - a.at) * Vector3.new(1, 0, 1)
				else Vector3.zero
			local far = if car then off.Magnitude else math.huge
			a.since += dt
			if a.mood ~= "run" and car then
				if
					far < AFRAID * (0.75 + 0.5 * Rng.even(a.seed, 0, 1)) and speed > 3
					or far < 38 and a.since > 1
				then
					away(place, herd, a, car.root.Position)
				elseif a.mood == "graze" and far < WARY and speed > 2 then
					a.mood, a.since = "watch", 0
				elseif a.mood == "watch" and a.since > 9 and far > WARY then
					a.mood, a.since = "graze", 0
				end
			end
			if a.mood == "run" then
				local pace = RUN * math.min(1, 0.3 + a.since * 1.2)
				a.way = a.way:Lerp(a.goal, 1 - math.exp(-6 * dt)).Unit
				a.at += a.way * pace * dt
				table.clear(now)
				local share = math.min(1, a.since * 3)
				set(Poses.stand, 1 - share)
				cycle(Poses.bound, a.since * 1.9 + a.seed * 0.13, share)
				done(0, 0, 0)
				if a.since > 11 or far > 420 then
					a.gone = true
					a.body.model:Destroy()
					a.body = nil
					continue
				end
			else
				local want = if a.mood == "watch"
					then 1
					elseif math.noise(time / 9, a.seed * 1.7) > 0.12 then 1
					else 0
				a.head += (want - a.head) * (1 - math.exp(
					-(if a.mood == "watch" then 7 else 2) * dt
				))
				-- Between mouthfuls they move on a few steps
				local go = if a.mood == "graze"
						and math.noise(time / 14, a.seed * 3.1) > 0.22
					then 1
					else 0
				a.step += (go - a.step) * (1 - math.exp(-2.5 * dt))
				if a.step > 0.02 then
					a.at += a.way * a.step * WALK * dt
					a.trod += a.step * WALK * dt / (STRIDE * a.size)
				end
				stand(a, time)
			end
			-- The first time, the map says how high the ground is there
			if a.at.Y == 0 then
				a.at += Vector3.yAxis * Terrain.height(County.load().model, a.at.X, a.at.Z)
			end
			local y = ground(a.at)
			if y then
				a.at = Vector3.new(a.at.X, y, a.at.Z)
			end
			if a.at.Y ~= 0 then
				local base = CFrame.lookAlong(a.at, a.way)
					* CFrame.new(0, (now.high / STUD + HIP) * a.size, 0)
					* CFrame.Angles(rad(now.lean), 0, 0)
					* CFrame.new(0, -HIP * a.size, 0)
				Body.pose(a.body, base, turns)
			end
			-- Eyes throw the lamps back when they look towards them
			local shine = lamps and far < 330 and a.mood ~= "run" and a.head > 0.5
			for _, p in a.eyes do
				p.Material = if shine then Enum.Material.Neon else Enum.Material.SmoothPlastic
				p.Color = if shine
					then Color3.fromRGB(196, 232, 190)
					else Color3.fromRGB(16, 12, 10)
			end
		end
	end
end

return Deer
