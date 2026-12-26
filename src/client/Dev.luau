--!strict
-- Studio only: lets the test tools work the car and the camera by name.
local RunService = game:GetService("RunService")
local Driver = require(script.Parent.Driver)
local View = require(script.Parent.View)
local Visuals = require(script.Parent.Visuals)

local Do: { [string]: (...any) -> any } = {}
function Do.see()
	local car = Driver.ride
	if not car then
		return "not in a car"
	end
	local f, c = car.feed, car.chassis
	return ("ready %s live %s grounded %d mph %.1f rpm %d gear %d running %s fuel %.1f heat %.0f on %s drop %.2f %.2f %.2f %.2f at %s"):format(
		tostring(car.ready),
		tostring(car.live),
		c.grounded,
		f.speed * 2.237,
		f.rpm,
		f.gear,
		tostring(f.running),
		f.fuel,
		f.heat,
		c.surface[1],
		f.drop[1],
		f.drop[2],
		f.drop[3],
		f.drop[4],
		tostring(car.root.Position)
	)
end
function Do.pace()
	local Pace = require(script.Parent.Pace)
	return ("%.0f frames a second, level %d"):format(Pace.rate, Pace.level)
end
-- Wait until a car comes the other way with its lamps in our eyes
function Do.oncoming(seconds: number): string
	local Traffic = require(script.Parent.Traffic)
	local began = os.clock()
	while os.clock() - began < seconds do
		local eye = workspace.CurrentCamera.CFrame
		for _, car in Traffic.cars do
			if car.body and car.root and car.body.dazzle > 0.4 then
				local to = car.root.Position - eye.Position
				if to.Magnitude < 260 and to.Unit:Dot(eye.LookVector) > 0.9 then
					return ("%.0f studs, dazzle %.2f"):format(to.Magnitude, car.body.dazzle)
				end
			end
		end
		task.wait()
	end
	return "none came"
end
-- Put the camera under the nearest geese (or hawk), looking up at them
function Do.birds(what: string)
	local geese, hawk = require(script.Parent.Birds).near()
	local at = if what == "hawk" then hawk else geese
	if not at then
		return "none near"
	end
	local car = Driver.ride
	if not car then
		return "no car"
	end
	local till = os.clock() + 12
	task.spawn(function()
		while os.clock() < till do
			local g, h = require(script.Parent.Birds).near()
			local to = (if what == "hawk" then h else g) or at
			local from = to
				+ if what == "hawk" then Vector3.new(9, -9, 12) else Vector3.new(26, -16, 34)
			View.free = (car.root.CFrame * car.origin):ToObjectSpace(CFrame.lookAt(from, to))
			task.wait()
		end
	end)
	return `{what} at {at}`
end
-- Deer out at any hour, and where they are
function Do.deer(always: boolean?)
	local Deer = require(script.Parent.Deer)
	Deer.always = always ~= false
	task.wait(4)
	return Deer.report()
end
-- The camera low beside the nearest puddle
function Do.puddles()
	local Puddles = require(script.Parent.Puddles)
	local eye, best, close = workspace.CurrentCamera.CFrame.Position, nil :: BasePart?, math.huge
	for _, p in workspace.Puddles:GetChildren() do
		local far = ((p :: BasePart).Position - eye).Magnitude
		if far < close then
			best, close = p :: BasePart, far
		end
	end
	local car = Driver.ride
	if best and car then
		local from = best.Position + best.CFrame.LookVector * -16 + Vector3.new(0, 4.5, 0)
		View.free = (car.root.CFrame * car.origin):ToObjectSpace(CFrame.lookAt(from, best.Position))
	end
	return Puddles.report()
end
-- The camera beside the nearest deer, so many studs off
function Do.deerat(away: number)
	local at, way, mood = require(script.Parent.Deer).first()
	local car = Driver.ride
	if not (at and way and car) then
		return "no deer"
	end
	local from = at + way:Cross(Vector3.yAxis) * away + way * away * 0.5 + Vector3.new(0, 4.5, 0)
	View.free = (car.root.CFrame * car.origin):ToObjectSpace(
		CFrame.lookAt(from, at + Vector3.new(0, 3, 0))
	)
	return mood
end
-- Ride along in front of (or, below zero, behind) the nearest traffic vehicle of this kind
local riding = 0
function Do.near(kind: string, away: number, seconds: number, halted: boolean?)
	local Traffic = require(script.Parent.Traffic)
	local began = os.clock()
	while os.clock() - began < seconds do
		local mine = Driver.ride
		if not mine then
			return "no car"
		end
		local best, far = nil :: any, 700
		for _, car in Traffic.cars do
			if car.kind == kind and car.root and (not halted or car.arm > 0.9) then
				local d = (car.root.Position - mine.root.Position).Magnitude
				if d < far then
					best, far = car, d
				end
			end
		end
		if best then
			riding += 1
			local ride = riding
			task.spawn(function()
				local till = os.clock() + 7
				while
					os.clock() < till
					and riding == ride
					and best.root
					and best.root.Parent
					and Driver.ride == mine
				do
					local base = Traffic.base(best) :: CFrame
					local eye = base * Vector3.new(-math.abs(away) * 0.62, 6.5, -away)
					View.free = (mine.root.CFrame * mine.origin):ToObjectSpace(
						CFrame.lookAt(eye, base * Vector3.new(0, 4, 0))
					)
					game:GetService("RunService").PreRender:Wait()
				end
				if riding == ride then
					View.free = nil
				end
			end)
			task.wait(1)
			return ("%s %.0f studs away"):format(kind, far)
		end
		task.wait(0.5)
	end
	return "no " .. kind
end
function Do.marks()
	return require(script.Parent.Marks).report()
end
-- Up to a speed in m/s, then the handbrake and the brakes hard on
function Do.skid(pace: number)
	local ride = Driver.ride :: any
	if not ride then
		return "no car"
	end
	local began = os.clock()
	Driver.override = { throttle = 1 }
	while ride.chassis.speed < pace and os.clock() - began < 25 do
		task.wait()
	end
	local top = ride.chassis.speed
	Driver.override = { brake = 1, handbrake = 1 }
	task.wait(0.9)
	return ("braked from %.0f m/s"):format(top)
end
function Do.glare()
	return ("%.2f"):format(require(script.Parent.Glare).level)
end
function Do.surfaces(how: string)
	local Models = require(game:GetService("ReplicatedStorage").Shared.Models)
	Models.fresh(Driver.ride.model)
	return how
end
-- How far the lowest point of each tyre is above the ground, in centimetres, and which surface each cabin part wears
function Do.gap()
	local car = Driver.ride
	local rule = RaycastParams.new()
	rule.FilterType = Enum.RaycastFilterType.Exclude
	rule.FilterDescendantsInstances =
		{ car.model, game:GetService("Players").LocalPlayer.Character :: any }
	local tall: { [string]: BasePart } = {}
	for _, p in car.model:GetDescendants() do
		local move = p:GetAttribute("Move")
		if move and string.sub(move, 1, 6) == "Wheel_" and p:IsA("BasePart") then
			if not tall[move] or p.Size.Y > tall[move].Size.Y then
				tall[move] = p
			end
		end
	end
	local out = {}
	for move, p in tall do
		local hit = workspace:Raycast(p.Position, Vector3.new(0, -12, 0), rule)
		local low = p.Position.Y - math.max(p.Size.Y, p.Size.Z) / 2 -- round, so its tallest side is its diameter
		table.insert(
			out,
			("%s %s %.1f cm above %s"):format(
				move,
				p.Name,
				if hit then (low - hit.Position.Y) * 28 else 999,
				if hit then hit.Instance.Name else "nothing"
			)
		)
	end
	return table.concat(out, "; ")
end
function Do.wears()
	local out = {}
	for _, p in Driver.ride.model:GetDescendants() do
		local name = p:GetAttribute("Skin")
		if name then
			local s = p:FindFirstChildOfClass("SurfaceAppearance")
			out[name] = (out[name] or (if s then "" else "BARE ")) .. p.Name .. " "
		end
	end
	local rows = {}
	for name, parts in out do
		table.insert(rows, name .. ": " .. parts:sub(1, 160))
	end
	return table.concat(rows, " | ")
end
-- What of the driver sticks out above the roof
function Do.head()
	local car = Driver.car
	local body = game:GetService("Players").LocalPlayer.Character
	local out = {}
	for _, p in body:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			local at = (car.root.CFrame * car.origin):ToObjectSpace(p.CFrame)
			local half = p.Size / 2
			local top = at.Y
				+ math.abs(at.RightVector.Y) * half.X
				+ math.abs(at.UpVector.Y) * half.Y
				+ math.abs(at.LookVector.Y) * half.Z
			if top * 0.28 > 1.3 then
				local a = p.Parent :: any
				table.insert(
					out,
					("%s %.2f m %s"):format(
						a.Name .. "." .. p.Name,
						top * 0.28,
						if a:IsA("Accessory") then a.AccessoryType.Name else ""
					)
				)
			end
		end
	end
	return table.concat(out, "; ")
end
function Do.map(id, zoom)
	local Map = require(script.Parent.Map)
	Map.toggle(id ~= false)
	if id then
		Map.go(id)
		Map.zoom(zoom or 1.25)
	end
end
function Do.skins()
	local Models = require(game:GetService("ReplicatedStorage").Shared.Models)
	local out = {}
	for _, n in { "plastic", "vinyl", "headliner", "cloth", "asphalt" } do
		for _, k in { "_c", "_n", "_r" } do
			table.insert(out, Models.look(n .. k .. "0"))
		end
	end
	return table.concat(out, "; ")
end
-- Look at every control in turn: does its name come up, and does a click change something?
function Do.reach(only: string?)
	local Reach = require(script.Parent.Reach)
	local car = Driver.ride
	if not car then
		return "not in a car"
	end
	View.inside, View.free = true, nil
	local out = {}
	for _, use in if only then { only } else Reach.uses() do
		Reach.aim(use)
		task.wait(0.15)
		local name = Reach.name()
		local Http = game:GetService("HttpService")
		local function state(): string
			local s = table.clone(car.cabin) :: any
			s.blink, s.sweep = nil, nil
			local c = car.chassis.state
			return Http:JSONEncode(s)
				.. tostring(c.wanted)
				.. tostring(c.fourWheel)
				.. tostring(Driver.parked)
		end
		-- Where every moving part is, so that a switch with nothing to see is caught
		local function pose(): { [string]: CFrame }
			local at = {}
			for part, m in car.movers do
				at[part] = m.at or CFrame.identity
			end
			return at
		end
		local before, stood = state(), pose()
		Reach.click(1)
		task.wait(0.6)
		local same = state() == before
		local moved = {}
		for part, cf in pose() do
			if
				not cf:FuzzyEq(stood[part], 1e-3)
				and not (
					string.find(part, "Needle")
					or string.find(part, "^Wheel_")
					or string.find(part, "^Caliper")
					or string.find(part, "^Axle")
				)
			then
				table.insert(moved, part)
			end
		end
		if string.match(use, "^door") and not same then
			Driver.use({ kind = "door", index = tonumber(string.match(use, "%d")) }) -- shut it again
			task.wait(0.9)
		end
		table.insert(
			out,
			("%s=%s%s [%s]"):format(
				use,
				name or "NO NAME",
				if same then " NOTHING CHANGED" else "",
				table.concat(moved, " ")
			)
		)
	end
	return table.concat(out, "; ")
end
-- Wipers in slow motion, for pictures
function Do.slow(seconds: number)
	local Cabin = require(game:GetService("ReplicatedStorage").Shared.Drive.Cabin)
	for i = 1, 3 do
		Cabin.WIPE[i], Cabin.SWEEP[i] = seconds, seconds + 0.1
	end
end
function Do.mist(level: number?)
	local Glass = require(script.Parent.Glass)
	if level then
		Glass.set(level)
	end
	return Glass.level
end
function Do.touch(on: boolean)
	require(script.Parent.Touch).force = on
end
function Do.traffic()
	return require(script.Parent.Traffic).report()
end
function Do.plants()
	return require(script.Parent.Plants).report()
end
function Do.hear()
	return require(script.Parent.Sound).report()
end
function Do.help(on: boolean)
	require(script.Parent.Hud).busy = not on
	local hud = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("Hud")
	if hud then
		(hud :: ScreenGui).Enabled = on
	end
end
function Do.pedals(throttle, brake, steer, handbrake)
	Driver.override = if throttle
		then { throttle = throttle, brake = brake, steer = steer, handbrake = handbrake }
		else nil
end
function Do.press(name: string)
	Driver.press(Enum.KeyCode[name])
end
function Do.use(kind: string, index: number?, value: any)
	Driver.use({ kind = kind, index = index, value = value })
end
function Do.look(yaw: number, pitch: number, inside: boolean?)
	View.yaw, View.pitch, View.inside, View.free =
		math.rad(yaw), math.rad(pitch), inside ~= false, nil
end
-- A camera that rides along, placed from the car's own axes, in metres
function Do.stand(x: number, y: number, z: number, tx: number, ty: number, tz: number)
	local car = Driver.ride
	if car then
		local function at(a: number, b: number, c: number): Vector3
			return Vector3.new(a, c, -b) / 0.28
		end
		View.free = CFrame.lookAt(at(x, y, z), at(tx, ty, tz))
	end
end
-- Look at someone waiting, or at the nearest walker, from in front of them; metres away
-- How long each kind of car took to fetch
function Do.fetched(): string
	return game:GetService("HttpService"):JSONEncode(Visuals.fetched)
end
-- Look at the nearest road sign that says this, or with nothing the nearest mailbox, from in front of it
function Do.sign(text: string?): string
	local car = Driver.ride
	local county = workspace:FindFirstChild("County") :: any
	if not car or not county then
		return "no car"
	end
	local best: BasePart?, far = nil, math.huge
	local function try(part: BasePart)
		local d = (part.Position - car.root.Position).Magnitude
		if d < far then
			best, far = part, d
		end
	end
	if text then
		for _, m in county.Signs:GetChildren() do
			local face = m:GetAttribute("Text") == text and m:FindFirstChild("Face", true)
			if face then
				try(face)
			end
		end
	else
		for _, p in county.Mailboxes:GetChildren() do
			if string.sub(p.Name, 1, 8) == "Mailbox_" then
				try(p)
			end
		end
	end
	if not best then
		return "none"
	end
	local eye = if text then CFrame.new(2.4, -1.2, -6.5) else CFrame.new(3.2, 1.2, -4.2)
	View.free = (car.root.CFrame * car.origin):ToObjectSpace(
		CFrame.lookAt((best.CFrame * eye).Position, best.Position)
	)
	return ("%s, %.0f studs away"):format((best.Parent :: Instance).Name, far)
end
function Do.face(what: string, away: number, high: number?)
	local car = Driver.ride
	local at: CFrame? = nil
	if what == "waiting" then
		local home = workspace:FindFirstChild("Waiting")
		local place = home and home:GetChildren()[1]
		at = place and place:GetAttribute("At")
	else
		at = require(script.Parent.People).nearest()
	end
	if car and at then
		local up = high or 1.5
		local eye = at * Vector3.new(0.35 * away / 0.28, up / 0.28, -away / 0.28)
		local to = at.Position + Vector3.yAxis * (math.min(up, 1.5) - 0.08 * away) / 0.28
		View.free = (car.root.CFrame * car.origin):ToObjectSpace(CFrame.lookAt(eye, to))
		return "seen"
	end
	return "nobody"
end
-- Drive the sample road for a while and report the worst of it
-- Stand in front of a building, metres from its door, a little to one side
function Do.front(kind: string, away: number, high: number?, aside: number?)
	local car, town = Driver.ride, workspace:FindFirstChild("Town")
	local near, best = nil, 1e9
	for _, m in if town then town:GetChildren() else {} do
		if m.Name == kind and m:IsA("Model") and car then
			local d = (m:GetPivot().Position - car.root.Position).Magnitude
			if d < best then
				near, best = m, d
			end
		end
	end
	if not (car and near) then
		return "no " .. kind
	end
	local cf = near:GetPivot()
	local _, size = near:GetBoundingBox()
	local eye = cf * Vector3.new((aside or 0.45) * away / 0.28, (high or 1.7) / 0.28, away / 0.28)
	local to = cf.Position + Vector3.yAxis * math.min(size.Y * 0.4, 14)
	View.free = (car.root.CFrame * car.origin):ToObjectSpace(CFrame.lookAt(eye, to))
	return ("%s %.0f studs off, %d parts"):format(kind, best, #near:GetDescendants())
end
-- A way with evenly spaced points and rounded corners, as a car can drive it
local FLAT = Vector3.new(1, 0, 1)
local function rounded(line: { Vector3 }): { Vector3 }
	local even = { line[1] }
	for i = 2, #line do
		local a, b = line[i - 1], line[i]
		local n = math.max(1, math.ceil((b - a).Magnitude / 2))
		for k = 1, n do
			table.insert(even, a:Lerp(b, k / n))
		end
	end
	for _ = 1, 2 do
		local smooth = table.clone(even)
		for i = 2, #even - 1 do
			local reach = math.min(i - 1, #even - i, 5)
			local sum = Vector3.zero
			for k = i - reach, i + reach do
				sum += even[k]
			end
			smooth[i] = sum / (2 * reach + 1)
		end
		even = smooth
	end
	return even
end

-- Drive a way: steer for a point on it a little ahead of the rear axle, on the circle that leads there
local function pursue(car: any, seconds: number, pace: number, given: { Vector3 }): string
	local spec, line = car.chassis.spec, rounded(given)
	local limits = table.create(#line, pace / 0.28)
	local caps =
		require(game:GetService("ReplicatedStorage").Shared.Drive.Pilot).caps(line, limits, 0)
	local start, held = os.clock(), os.clock()
	local near, tries, worst, top = 1, 0, 0, 0
	local polite, boldUntil = os.clock(), 0
	while os.clock() - start < seconds and near < #line - 1 do
		local base = car.root.CFrame * car.origin
		local axle = (base * CFrame.new(0, 0, spec.wheelbase / 2 / 0.28)).Position
		local best = math.huge
		for i = near, math.min(#line, near + 30) do
			local far = ((line[i] - axle) * FLAT).Magnitude
			if far < best then
				best, near = far, i
			end
		end
		worst = math.max(worst, best)
		local speed = math.abs(car.feed.speed)
		local reach, k = 13 + speed * 1.9, near
		while k < #line and ((line[k] - axle) * FLAT).Magnitude < reach do
			k += 1
		end
		local to = (base.Rotation + axle):PointToObjectSpace(line[k])
		local far = math.max(math.sqrt(to.X * to.X + to.Z * to.Z), 4)
		local bend = 2 * to.X / (far * far) * (spec.wheelbase / 0.28)
		local lock = if -to.Z < 0 then math.sign(to.X) else math.atan(bend) / spec.maxSteer
		local limit = require(game:GetService("ReplicatedStorage").Shared.Drive.Steering).limit(
			spec,
			speed,
			0.85
		)
		local want =
			math.max(caps[math.min(#line, near + 2)] * 0.28, if near < #line - 6 then 2 else 0.8)
		if best > 7 then
			want = math.min(want, 4)
		end
		-- Anyone standing or driving ahead, looking along the bend we are about to take
		local free = want
		for _, other in require(script.Parent.Traffic).cars do
			if other.root then
				local rel = base:PointToObjectSpace(other.root.Position)
				local ahead = -rel.Z
				local side = rel.X - bend * ahead * ahead / 2 / (spec.wheelbase / 0.28)
				if ahead > 0 and ahead < 90 and math.abs(side) < 7 then
					want = math.min(want, math.max(0, (ahead - 34) * 0.28 / 1.8))
				end
			end
		end
		-- Two polite drivers would wait for each other for ever
		if want > 1 or speed > 1 then
			polite = if os.clock() < boldUntil then polite else os.clock()
		elseif os.clock() - polite > 7 then
			polite, boldUntil = os.clock(), os.clock() + 5
		end
		if os.clock() < boldUntil then
			want = math.min(free, 2.5)
		end
		if speed > 0.4 or want < 1 then
			held = os.clock()
		elseif os.clock() - held > 3 then
			tries += 1
			print(("stuck %d, %.0f studs off:"):format(tries, best), Do.bump(), Do.see())
			local till = os.clock() + math.min(2.5 + tries, 8)
			while os.clock() < till do
				-- Backwards on the same circle but turned round, so the nose swings towards the way
				Driver.override = {
					throttle = 0,
					brake = if car.feed.gear == -1 then 0.45 else 1,
					steer = if tries % 3 == 0 then 0 else -math.sign(to.X),
					handbrake = 0,
				}
				task.wait()
			end
			held = os.clock()
			continue
		end
		local gap = want - car.feed.speed
		Driver.override = {
			throttle = math.clamp(gap * 0.3 + (if speed < 1 then 0.15 else 0), 0, 1),
			brake = math.clamp(-gap * 0.15, 0, 1),
			steer = math.clamp(lock / limit, -1, 1),
			handbrake = 0,
		}
		top = math.max(top, speed)
		task.wait()
	end
	Driver.override = { throttle = 0, brake = 0.6, steer = 0, handbrake = 0 }
	return ("top %.1f mph, furthest off line %.1f studs, %d of %d points, stuck %d times, "):format(
		top * 2.237,
		worst,
		near,
		#line,
		tries
	) .. Do.see()
end

function Do.follow(seconds: number, pace: number, line: { Vector3 }?)
	local car = Driver.car
	if not car then
		return "not driving"
	end
	if line then
		return pursue(car, seconds, pace, line)
	end
	local worst, top, start = 0, 0, os.clock()
	while os.clock() - start < seconds do
		local base = car.root.CFrame * car.origin
		local ahead = base * Vector3.new(0, 0, -(7 + math.abs(car.feed.speed) * 2.3))
		local t = 1000 - ahead.Z
		local x = 48 * (1 - math.cos(t / 230))
			- 14 * math.sin(t / 95) * math.min(1, math.max(0, t) / 300)
			- 0.2
		local here = base:PointToObjectSpace(Vector3.new(x, base.Y, ahead.Z))
		local gap = pace - car.feed.speed
		Driver.override = {
			throttle = math.clamp(gap * 0.25, 0, 1),
			brake = math.clamp(-gap * 0.12, 0, 1),
			steer = math.clamp(math.atan2(here.X, -here.Z) * 2.4, -1, 1),
			handbrake = 0,
		}
		worst, top = math.max(worst, math.abs(here.X)), math.max(top, car.feed.speed)
		task.wait()
	end
	return ("top %.1f mph, furthest off line %.1f studs, "):format(top * 2.237, worst) .. Do.see()
end

-- What the car's body is up against, and how it stands
function Do.bump()
	local car = Driver.car
	local rule = OverlapParams.new()
	rule.FilterType = Enum.RaycastFilterType.Exclude
	rule.FilterDescendantsInstances =
		{ car.model, game:GetService("Players").LocalPlayer.Character :: any }
	local out, base = {}, car.root.CFrame * car.origin
	for _, box in
		require(game:GetService("ReplicatedStorage").Shared.Drive.Rig).Layouts[car.kind].hull
	do
		local at = base * CFrame.new(Vector3.new(box.at.X, box.at.Z, -box.at.Y) / 0.28)
		local size = Vector3.new(box.size.X, box.size.Z, box.size.Y) / 0.28 + Vector3.one
		for _, p in workspace:GetPartBoundsInBox(at, size, rule) do
			if p.CanCollide and p.Name ~= "Terrain" then
				local off = base:PointToObjectSpace(p.Position) * 0.28
				out[p:GetFullName()] = ("%.1f %.1f %.1f m"):format(off.X, off.Y, -off.Z)
			end
		end
	end
	local rows = {}
	for name, where in out do
		table.insert(rows, name .. " at " .. where)
	end
	return ("nose up %.0f, lean %.0f, touching: %s"):format(
		math.deg(math.asin(base.LookVector.Y)),
		math.deg(math.asin(base.RightVector.Y)),
		table.concat(rows, "; ")
	)
end
-- Run into real traffic: mine and theirs in m/s, side in metres, turn in degrees (180 is head-on), ahead in metres.
-- How far the car tipped, how high it went, how fast it was thrown and turned
function Do.ram(
	kind: string,
	mine: number,
	theirs: number,
	side: number,
	turn: number,
	ahead: number
): string
	local Traffic = require(script.Parent.Traffic)
	local car = Driver.car
	local root = car.root
	local home, base = root.CFrame, root.CFrame * car.origin
	local way = base.Rotation * CFrame.Angles(0, math.rad(turn), 0)
	local meet = base * CFrame.new(side / 0.28, 0, -ahead / 0.28)
	local other = {
		id = 900,
		kind = kind,
		paint = 3,
		shots = {} :: { any },
		roll = 0,
		dip = 0,
		speed = 0,
		horn = false,
		arm = 0,
		throttle = 0,
		seen = math.huge,
		feed = { running = true, rpm = 800, throttle = 0, speed = 0 },
	}
	local function plan(from: number, v: number)
		table.clear(other.shots)
		local _, yaw = way:ToOrientation()
		for i = 0, 40 do
			table.insert(other.shots, {
				time = from + i * 0.1,
				position = meet.Position + way.LookVector * v / 0.28 * i * 0.1,
				yaw = yaw,
				pitch = 0,
				v = v / 0.28,
				flags = 0,
			})
		end
	end
	plan(workspace:GetServerTimeNow(), 0)
	Traffic.cars[900] = other :: any
	local began = os.clock()
	while not other.body and os.clock() - began < 8 do
		task.wait()
	end
	plan(workspace:GetServerTimeNow() + 0.22, theirs)
	root.AssemblyLinearVelocity = base.LookVector * mine / 0.28
	local up, high, fast, spin, start = 1, 0, 0, 0, os.clock()
	while os.clock() - start < 2.2 do
		RunService.PreSimulation:Wait()
		up = math.min(up, root.CFrame.UpVector.Y)
		high = math.max(high, (root.Position.Y - home.Y) * 0.28)
		fast = math.max(fast, root.AssemblyLinearVelocity.Magnitude * 0.28)
		spin = math.max(spin, root.AssemblyAngularVelocity.Magnitude)
	end
	local moved = (root.Position - home.Position).Magnitude * 0.28
	other.seen = 0
	task.wait(0.1)
	root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	root.CFrame = home
	return ("%s %g+%g side %g turn %g: up %.2f high %.1f m fastest %.1f m/s spin %.1f moved %.1f m"):format(
		kind,
		mine,
		theirs,
		side,
		turn,
		up,
		high,
		fast,
		spin,
		moved
	)
end
-- Drive from one place to another as traffic would
function Do.trip(from: string, to: string, seconds: number, pace: number)
	local County = require(game:GetService("ReplicatedStorage").Shared.County)
	local line = require(game:GetService("ReplicatedStorage").Shared.County.Trips).path(
		County.lanes(),
		from,
		to
	)
	return if line then Do.follow(seconds, pace, line) else "no way there"
end
-- Take the first job on the board and do all of it by driving, as a player would. Ask Do.jobs() how it goes
local diary: { string } = {}
function Do.jobs()
	return table.concat(diary, " | ")
end
-- Reverse with the tail swinging away, until the way ahead is roughly in front
local function backOut(path: { Vector3 })
	local car = Driver.car
	local start, base = os.clock(), if car then car.root.Position else Vector3.zero
	while car and path[1] and os.clock() - start < 9 do
		if (car.root.Position - base).Magnitude > 26 then
			break -- far enough: behind the parking places stand poles and fences
		end
		local here = (car.root.CFrame * car.origin):PointToObjectSpace(path[1])
		local off = math.atan2(here.X, -here.Z)
		if math.abs(off) < math.rad(70) then
			break
		end
		Driver.override = {
			throttle = 0,
			brake = if car.feed.gear ~= -1 then 1 elseif car.feed.speed < -2 then 0 else 0.4,
			steer = -math.sign(off),
			handbrake = 0,
		}
		task.wait()
	end
	if car and math.abs(car.feed.speed) > 0.3 then
		Driver.override = { throttle = 0.4, brake = 0, steer = 0, handbrake = 0 }
		task.wait(0.8)
	end
end
function Do.job(pace: number, kind: string?)
	View.free = nil
	local Board = require(script.Parent.Board)
	local County = require(game:GetService("ReplicatedStorage").Shared.County)
	local Sites = require(game:GetService("ReplicatedStorage").Shared.County.Sites)
	local Trips = require(game:GetService("ReplicatedStorage").Shared.County.Trips)
	local function note(text: string)
		table.insert(diary, text)
		print("job test:", text)
	end
	table.clear(diary)
	note(Board.probe("board"))
	task.wait(1)
	note(Board.probe("take", Board.pick(kind)))
	task.wait(1)
	note(Board.probe("state"))
	-- It sets off from the place it stands at
	local from, seen, close = "motel", 0, math.huge
	for _, site in County.load().sites do
		local car = Driver.car
		local off = Vector3.new(site.stop.x, site.stop.y, site.stop.z)
			- (if car then car.root.Position else Vector3.zero)
		if off.Magnitude < close then
			from, close = site.id, off.Magnitude
		end
	end
	while true do
		local goal = Board.goal()
		seen += 1
		if not goal or seen > 8 then
			break
		end
		local site
		for _, s in County.load().sites do
			if (Vector3.new(s.stop.x, s.stop.y, s.stop.z) - goal.spot).Magnitude < 2 then
				site = s
			end
		end
		if not site then
			note("no place at the goal")
			break
		end
		local began = os.clock()
		local line = if site.id == from then {} else Trips.path(County.lanes(), from, site.id)
		if not line then
			note("no way to " .. site.name)
			break
		end
		-- Then in at the driveway and up to the marked spot
		local path = table.clone(line)
		-- Out by a driveway of the place we leave, in by one of the place we go to. The line runs to the middle of
		-- each frontage, so it is cut where the driveway meets it
		local function spot(place: any, u: number, deep: number): Vector3
			local x, z = Sites.at(place, u, deep)
			return Vector3.new(x, place.y, z)
		end
		local function nearest(at: Vector3): number
			local best, least = 1, math.huge
			for i, p in line do
				local far = ((p - at) * Vector3.new(1, 0, 1)).Magnitude
				if far < least then
					best, least = i, far
				end
			end
			return best
		end
		local first, last, out, into = 1, #line, nil :: number?, nil :: number?
		for _, s in County.load().sites do
			if s.id == from and #line > 0 then
				for _, d in s.drives do
					local k = nearest(spot(s, d.u, 0))
					if not out or k > first then
						out, first = d.u, k
					end
				end
				path = {}
				if out then
					-- Cutting the corner of the yard as anyone does: a square turn is tighter than a car can make
					table.insert(path, spot(s, out * 0.62, 37))
					table.insert(path, spot(s, out * 0.88, 27))
					table.insert(path, spot(s, out, 12))
					table.insert(path, spot(s, out, -4))
				end
			end
		end
		if #line > 0 then
			for _, d in site.drives do
				local k = nearest(spot(site, d.u, 0))
				if not into or k < last then
					into, last = d.u, k
				end
			end
			-- Swing out of the lane well before the driveway: from right beside it no car could turn in
			local gate = if into then spot(site, into, 4) else goal.spot
			for i = first + 2, last - 2 do
				if ((line[i] - gate) * Vector3.new(1, 0, 1)).Magnitude > 34 then
					table.insert(path, line[i])
				end
			end
			if into then
				table.insert(path, gate)
				table.insert(path, spot(site, into, 14))
				table.insert(path, spot(site, into * 0.88, 27))
				table.insert(path, spot(site, into * 0.62, 37))
			end
		end
		table.insert(path, goal.spot)
		if #line > 0 then
			backOut(path)
		end
		note(("to %s, %d points"):format(site.name, #path))
		note(Do.follow(240, pace, path))
		local car = Driver.car
		-- Missed the entrance: back up along the road and try it again
		for _ = 1, 3 do
			if not car or (car.root.Position - goal.spot).Magnitude * 0.28 < 12 then
				break
			end
			local till = os.clock() + 6
			while os.clock() < till do
				local back = car.feed.gear == -1
				Driver.override = {
					throttle = 0,
					brake = if back then math.clamp((3 + car.feed.speed) * 0.5, 0, 0.6) else 1,
					steer = 0,
					handbrake = 0,
				}
				task.wait()
			end
			Driver.override = { throttle = 0.3, brake = 0, steer = 0, handbrake = 0 }
			note(
				"again: "
					.. Do.follow(40, 3, table.move(path, math.max(1, #path - 4), #path, 1, {}))
			)
		end
		for _ = 1, 60 do
			if not car or math.abs(car.feed.speed) < 0.3 then
				break
			end
			task.wait(0.1)
		end
		-- The foot off the brake: held at a standstill it means reverse
		Driver.override = { throttle = 0, brake = 0, steer = 0, handbrake = 1 }
		note(
			("%d s, stopped %.1f m from the spot"):format(
				os.clock() - began,
				if car then (car.root.Position - goal.spot).Magnitude * 0.28 else -1
			)
		)
		for _ = 1, 5 do
			task.wait(0.8)
			note(Board.probe("button"))
			Board.here()
			task.wait(1.2)
			local next = Board.goal()
			if not next or (next.spot - goal.spot).Magnitude > 2 then
				break
			end
		end
		note(Board.probe("state"))
		Driver.override = nil
		from = site.id
	end
	note("finished: " .. Board.probe("state"))
end
function Do.board(what, value)
	return require(script.Parent.Board).probe(what, value)
end
function Do.open(on)
	require(script.Parent.Board).toggle(on)
end
local hook = Instance.new("BindableFunction")
hook.Name = "DevHook"
hook.OnInvoke = function(name: string, ...: any)
	return Do[name](...)
end
hook.Parent = script.Parent
return Do
