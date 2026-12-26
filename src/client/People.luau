--!strict
-- A few people about on the sidewalks. Where each one is follows from the clock alone, so everybody sees the same ones
-- without a word sent. They keep in at night and most of them in the rain.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local County = require(Shared.County)
local Roads = require(Shared.County.Roads)
local Body = require(script.Parent.Body)

local People = {}
local STUD = 0.28
People.seen = 420 -- studs
local EVERY = 260 -- studs of sidewalk to each person
local MOST = 26

type Walk = {
	road: any,
	side: number,
	from: number,
	long: number,
	pace: number,
	start: number,
	who: number,
}
local walks: { Walk } = {}
local bodies: { [Walk]: Body.Body } = {}
local making: { [Walk]: boolean } = {}
local WHO = { "Joe", "Ruth", "Dale", "Nia", "Ken", "Okafor", "Priya", "Tess" }
local rad = math.rad
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local function plan()
	local random = Random.new(412)
	for _, road in County.load().roads do
		local from: number? = nil
		for s = 0, road.len, 20 do
			local paved = Roads.class(road, s).walk > 0
			if paved and not from then
				from = s
			elseif from and (not paved or s + 20 > road.len) then
				local first, last = from + 30, s - 30
				from = nil
				while last - first > 120 and #walks < MOST do
					local long = math.min(last - first, random:NextNumber(220, 420))
					table.insert(walks, {
						road = road,
						side = if random:NextNumber() < 0.5 then -1 else 1,
						from = first,
						long = long,
						pace = random:NextNumber(1.15, 1.5) / STUD,
						start = random:NextNumber(0, 600),
						who = (#walks * 3) % #WHO + 1,
					})
					first += EVERY
				end
			end
		end
	end
end

local function build(walk: Walk)
	if making[walk] then
		return
	end
	making[walk] = true
	task.spawn(function()
		bodies[walk] = Body.make(WHO[walk.who], "Walk")
		making[walk] = nil
	end)
end

local turns: { [string]: CFrame } = {}
local function stride(phase: number, now: number, who: number)
	for side, shift in { Left = 0, Right = math.pi } do
		local a = phase + shift
		turns[side .. "Hip"] = CFrame.Angles(rad(23 * math.sin(a)), 0, 0)
		-- The knee gives as the leg comes forward, and is nearly straight as it lands
		turns[side .. "Knee"] = CFrame.Angles(rad(-4 - 46 * math.max(0, math.cos(a)) ^ 2), 0, 0)
		turns[side .. "Shoulder"] = CFrame.Angles(rad(-19 * math.sin(a)), 0, 0)
		turns[side .. "Elbow"] = CFrame.Angles(rad(16 - 8 * math.sin(a)), 0, 0)
	end
	-- The chest turns against the hips, and the head stays with the way they are going
	local twist = 5 * math.sin(phase)
	turns.Waist = CFrame.Angles(rad(-2), rad(twist), 0)
	local side, up = Body.glance(now, who)
	turns.Neck = CFrame.Angles(rad(up * 0.6), rad(side * 0.6 - twist), 0)
end

-- For the test tools: where the closest one stands
local spots: { [Walk]: CFrame } = {}
function People.nearest(): CFrame?
	local eye = workspace.CurrentCamera.CFrame.Position
	local best, found = math.huge, nil
	for w, at in spots do
		if bodies[w] and (at.Position - eye).Magnitude < best then
			best, found = (at.Position - eye).Magnitude, at
		end
	end
	return found
end

function People.step(_dt: number)
	if #walks == 0 then
		plan()
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	local now = workspace:GetServerTimeNow() % 86400
	local hour = workspace:GetAttribute("Clock") or 12
	local share = if hour < 6.5 or hour > 22 then 0 elseif hour > 19.5 then 0.4 else 1
	if (workspace:GetAttribute("Rain") or 0) > 0.25 then
		share *= 0.35
	end
	for i, w in walks do
		local out = (i * 7) % #walks < share * #walks
		local along = ((now + w.start) * w.pace) % (2 * w.long)
		local back = along > w.long
		local s = w.from + (if back then 2 * w.long - along else along)
		local edge = Roads.read(w.road, if w.side > 0 then w.road.pr else w.road.pl, s)
		local rim = Roads.read(w.road, if w.side > 0 then w.road.rr else w.road.rl, s)
		local o = w.side * (edge + (rim - edge) * (if back then 0.72 else 0.5))
		local x, z = Roads.point(w.road, s, o)
		local at = Vector3.new(x, Roads.surface(w.road, s, o), z)
		local body = bodies[w]
		if not out or (at - eye).Magnitude > People.seen then
			if body then
				body.model:Destroy()
				bodies[w] = nil
			end
			continue
		end
		if not body then
			build(w)
			continue
		end
		params.FilterDescendantsInstances = { workspace.CurrentCamera }
		local hit = workspace:Raycast(at + Vector3.yAxis * 4, Vector3.yAxis * -12, params)
		if hit then
			at = hit.Position
		end
		local _, _, hx, hz = Roads.at(w.road, s)
		local way = Vector3.new(hx, 0, hz) * (if back then -1 else 1)
		local phase = along * STUD / 1.4 * 2 * math.pi
		stride(phase, now, i)
		local bob = 0.09 * math.abs(math.cos(phase)) - 0.09
		spots[w] = CFrame.lookAlong(at + Vector3.yAxis * bob, way)
		Body.pose(body, spots[w], turns)
	end
end

return People
