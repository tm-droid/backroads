--!strict
--[[
Rain on the windscreen of the car we sit in: drops land, grow, run together and slide, down at rest and up the glass at
speed, until a wiper takes them. Places on the glass are counted in columns and rows of the grid of points that
models/export.py measured on the real windscreen.
]]
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Models = require(ReplicatedStorage:WaitForChild("Shared").Models)
local Driver = require(script.Parent.Driver)
local Visuals = require(script.Parent.Visuals)

local Drops = {}
local MOST = 320
local AWAY = CFrame.new(0, -5000, 0)
local RUNS = 0.034 -- studs across at which a drop is too heavy to stay

type Drop = { u: number, v: number, size: number, pace: number, long: number, live: boolean }
type Blade = {
	part: string,
	pivot: Vector3,
	axis: Vector3,
	rest: Vector3,
	side: Vector3,
	reach: number,
	was: number,
}

local pool: { BasePart }, drops: { Drop }, frames: { CFrame } = {}, {}, {}
local screen: any = nil
local blades: { Blade } = {}
local was: Visuals.Car? = nil
local due, trail = 0, 0
local shown = false
local random = Random.new()

-- The spot and the way the glass faces there; nothing past its edge
local function spot(u: number, v: number): (Vector3?, Vector3)
	local c, r = math.floor(u), math.floor(v)
	if c < 0 or r < 0 or c >= screen.cols - 1 or r >= screen.rows - 1 then
		return nil, Vector3.zero
	end
	local base = r * screen.cols + c + 1
	local a, b, d, e =
		screen.at[base],
		screen.at[base + 1],
		screen.at[base + screen.cols],
		screen.at[base + screen.cols + 1]
	if a == 0 or b == 0 or d == 0 or e == 0 then
		return nil, Vector3.zero
	end
	local x, y = u - c, v - r
	local out = table.create(6, 0)
	for i = 1, 6 do
		out[i] = (a[i] * (1 - x) + b[i] * x) * (1 - y) + (d[i] * (1 - x) + e[i] * x) * y
	end
	return Vector3.new(out[1], out[2], out[3]), Vector3.new(out[4], out[5], out[6])
end

local function clear()
	for i, d in drops do
		d.live = false
		frames[i] = AWAY
	end
	if shown then
		workspace:BulkMoveTo(pool, frames, Enum.BulkMoveMode.FireCFrameChanged)
		shown = false
	end
end

local function fit(car: Visuals.Car)
	screen, blades = nil, {}
	local template = Models.get(car.kind)
	local text = template and template:GetAttribute("Screen")
	if type(text) ~= "string" then
		return
	end
	local data = HttpService:JSONDecode(text)
	for _, w in data.wipers or {} do
		local mover = car.movers[w.part]
		if mover then
			local tip = Vector3.new(w.tip[1], w.tip[2], w.tip[3]) - mover.pivot
			tip -= mover.axis * tip:Dot(mover.axis)
			table.insert(blades, {
				part = w.part,
				pivot = mover.pivot,
				axis = mover.axis,
				rest = tip.Unit,
				side = mover.axis:Cross(tip.Unit),
				reach = tip.Magnitude,
				was = 0,
			})
		end
	end
	screen = data
end

local function land(u: number, v: number, size: number)
	local free = nil
	for _, d in drops do
		if not d.live then
			free = d
			break
		end
	end
	local d = free or drops[random:NextInteger(1, MOST)]
	d.u, d.v, d.size, d.pace, d.long, d.live = u, v, size, 0, 1, true
end

function Drops.start()
	local model = Models.get("Drop")
	local first = model and model:FindFirstChildWhichIsA("BasePart", true)
	if not first then
		return
	end
	local home = Instance.new("Folder")
	home.Name = "Drops"
	home.Parent = workspace.CurrentCamera
	for i = 1, MOST do
		local p = first:Clone()
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow =
			true, false, false, false, false
		p.CFrame, p.Parent = AWAY, home
		pool[i], frames[i] = p, AWAY
		drops[i] = { u = 0, v = 0, size = 0, pace = 0, long = 1, live = false }
	end
end

function Drops.step(dt: number)
	local car = Driver.ride
	if #pool == 0 then
		return
	end
	if car ~= was then
		was = car
		clear()
		screen = nil
	end
	if not car or not car.ready then
		return
	end
	if not screen then
		fit(car)
		if not screen then
			return
		end
	end
	local rain = workspace:GetAttribute("Rain") or 0
	local speed = math.abs(car.feed.speed) -- metres a second
	if rain < 0.03 and not shown then
		return
	end
	dt = math.min(dt, 0.05)

	-- More drops meet the glass the faster you drive into them
	due += dt * 150 * rain * (0.5 + speed / 14)
	while due > 1 do
		due -= 1
		land(
			random:NextNumber(0, screen.cols - 1),
			random:NextNumber(0, screen.rows - 1),
			random:NextNumber(0.007, 0.02) * (0.7 + 0.5 * rain)
		)
	end

	-- What each blade passed over since the last frame
	local swept: { { blade: Blade, from: number, to: number } } = {}
	for _, b in blades do
		local mover = car.movers[b.part]
		local round, angle = (mover.own :: CFrame):ToAxisAngle()
		if round:Dot(b.axis) < 0 then
			angle = -angle
		end
		if angle ~= b.was then
			table.insert(swept, {
				blade = b,
				from = math.min(b.was, angle) - 0.03,
				to = math.max(b.was, angle) + 0.03,
			})
			b.was = angle
		end
	end

	local base = car.root.CFrame * car.origin
	-- Air pushes up the glass, weight pulls down it
	local lift = (speed / 17) ^ 2 - 1
	trail += dt
	local leave = trail > 0.07
	if leave then
		trail = 0
	end
	local any = false
	for i, d in drops do
		if not d.live then
			continue
		end
		if rain > 0.03 then
			d.size += dt * 0.0011 * rain * random:NextNumber(0, 2)
		else
			d.size -= dt * 0.0009 * (1 + speed / 6)
		end
		local heavy = d.size > RUNS or (speed > 14 and d.size > RUNS * 0.55)
		local goal = if heavy then lift * 5.5 * (d.size / RUNS) else 0
		d.pace += (goal - d.pace) * math.min(1, dt * 5)
		if math.abs(d.pace) > 0.05 then
			d.v += d.pace * dt
			d.u += math.sin(d.v * 5 + i) * 0.5 * dt * math.min(1, math.abs(d.pace))
			d.size -= dt * 0.004
			d.long = 1 + math.min(1.8, math.abs(d.pace) * 0.35)
			if leave and random:NextNumber() < 0.55 then
				land(d.u, d.v - math.sign(d.pace) * 0.14, random:NextNumber(0.005, 0.010))
			end
		else
			d.long += (1.08 - d.long) * math.min(1, dt * 3)
		end
		local p, n = spot(d.u, d.v)
		if not p or d.size < 0.004 then
			d.live, frames[i] = false, AWAY
			continue
		end
		local gone = false
		for _, s in swept do
			local b = s.blade
			local off = p - b.pivot
			local x, y = off:Dot(b.rest), off:Dot(b.side)
			local far = math.sqrt(x * x + y * y)
			if far < b.reach and far > b.reach * 0.2 then
				local angle = math.atan2(y, x)
				if angle > s.from and angle < s.to then
					gone = true
					break
				end
			end
		end
		if gone then
			d.live, frames[i] = false, AWAY
			continue
		end
		any = true
		local size = d.size
		pool[i].Size = Vector3.new(size * 2, size * 2 * d.long, size * 0.9)
		frames[i] = base * CFrame.lookAlong(p, -n, Vector3.yAxis)
	end
	workspace:BulkMoveTo(pool, frames, Enum.BulkMoveMode.FireCFrameChanged)
	shown = any
end

return Drops
