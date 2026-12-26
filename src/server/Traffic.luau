--!strict
-- Runs the traffic rules and tells every player where the cars are, ten times a second. The cars themselves are
-- drawn on each player's side by src/client/Traffic.luau.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage.Shared
local County = require(Shared.County)
local Fleet = require(Shared.Fleet)
local Flow = require(Shared.County.Flow)
local Models = require(Shared.Models)
local Net = require(Shared.Net)
local Pass = require(Shared.County.Pass)
local Rig = require(Shared.Drive.Rig)
local Roads = require(Shared.County.Roads)
local Terrain = require(Shared.County.Terrain)
local Vehicles = require(script.Parent.Vehicles)

local Traffic = {}
Traffic.most = 22
-- Called with the driver who went past a school bus while its red lamps were on
Traffic.passed = nil :: ((player: Player) -> ())?
local STEP = 0.1
-- Share of the full number out on the road at each hour, 0 to 23
local BUSY = {
	0.12,
	0.08,
	0.08,
	0.08,
	0.15,
	0.35,
	0.65,
	1,
	0.9,
	0.7,
	0.7,
	0.75,
	0.85,
	0.75,
	0.75,
	0.9,
	1,
	1,
	0.85,
	0.65,
	0.5,
	0.4,
	0.28,
	0.18,
}

local flow: Flow.Flow? = nil
function Traffic.start()
	local data = County.load()
	local made = Flow.new(County.lanes(), data, math.floor(os.time() % 100000))
	flow = made
	local dice = Random.new()
	local kinds: { Fleet.Kind } = {}
	for _, k in Fleet do
		if Models.has(k.name .. "Low") then
			table.insert(kinds, k)
		end
	end
	if #kinds == 0 then
		return
	end
	local function make()
		local clock = (workspace:GetAttribute("Clock") or 12) % 24
		local out, total = {}, 0
		for _, k in kinds do
			local now = k.hours == nil
			for _, h in k.hours or {} do
				now = now or clock >= h[1] and clock < h[2]
			end
			if now then
				total += k.share
				table.insert(out, k)
			end
		end
		local roll, pick = dice:NextNumber(0, total), out[1] or kinds[1]
		for _, k in out do
			pick = k
			roll -= k.share
			if roll <= 0 then
				break
			end
		end
		return {
			kind = pick.name,
			long = pick.long / Rig.STUD,
			base = pick.base / Rig.STUD,
			paint = dice:NextInteger(1, 12),
			school = pick.school,
		}
	end
	local number: { [string]: number } = {}
	for i, k in Fleet do
		number[k.name] = i
	end

	local function around(): ({ Flow.Thing }, { Vector3 })
		local things: { Flow.Thing }, eyes = {}, {}
		for model, r in Vehicles.records do
			local root = r.root
			local facing = root.CFrame.LookVector
			table.insert(things, {
				position = root.Position,
				facing = facing,
				v = if root.Anchored then 0 else root.AssemblyLinearVelocity:Dot(facing),
				long = Fleet[number[r.kind] or 1].long / Rig.STUD,
			})
			if not model.Parent then
				table.remove(things)
			end
		end
		for _, player in Players:GetPlayers() do
			local character = player.Character
			local root = character and character.PrimaryPart
			local human = character and character:FindFirstChildOfClass("Humanoid")
			if root and human then
				table.insert(eyes, root.Position)
				if not human.SeatPart then
					table.insert(things, {
						position = root.Position,
						facing = root.CFrame.LookVector,
						v = 0,
						long = 2,
						person = true,
					})
				end
			end
		end
		return things, eyes
	end

	-- A car's lane won't do here: that is already the one after its next turn
	local function roadAt(spot: Vector3): string?
		return Terrain.road(data.model.index, spot.X, spot.Z)
	end
	-- What anyone can brake with in this weather, m/s²
	local function braking(): number
		local wet, snow = workspace:GetAttribute("Wet") or 0, workspace:GetAttribute("Snow") or 0
		local bare = 7.5 - 2 * math.clamp(wet, 0, 1)
		return bare + (2.2 - bare) * math.clamp(snow * 3, 0, 1)
	end
	-- Drivers who go past a school bus with its red lamps on
	local stops: { [any]: Pass.Stop } = {}
	local function watch()
		local drivers: { Pass.Driver }? = nil
		for _, bus in made.cars do
			if bus.school ~= 2 then
				stops[bus] = nil
				continue
			end
			if not drivers then
				local list = {}
				for _, r in Vehicles.records do
					local driver = Vehicles.driver(r)
					if driver then
						table.insert(list, {
							key = driver,
							position = r.root.Position,
							velocity = r.root.AssemblyLinearVelocity,
						})
					end
				end
				drivers = list
			end
			local list = drivers :: { Pass.Driver }
			local stop = stops[bus] or Pass.new(bus.position, bus.facing, list, braking())
			stops[bus] = stop
			for _, driver in Pass.step(stop, bus.position, bus.facing, list) do
				-- A forecourt or a side road beside it does not count
				local home = roadAt(bus.position)
				for _, d in list do
					if
						d.key == driver
						and home
						and roadAt(d.position) == home
						and Traffic.passed
					then
						Traffic.passed(driver)
					end
				end
			end
		end
		for bus in stops do
			if not table.find(made.cars, bus) then
				stops[bus] = nil
			end
		end
	end

	local since, tended = 0, 9
	RunService.Heartbeat:Connect(function(dt)
		since += dt
		if since < STEP then
			return
		end
		local step = math.min(since, 0.25)
		since = 0
		tended += step
		local now = workspace:GetServerTimeNow()
		local things, eyes = around()
		if tended > 1 then
			tended = 0
			local hour = math.floor(workspace:GetAttribute("Clock") or 12) % 24
			Flow.tend(made, eyes, math.round(Traffic.most * BUSY[hour + 1]), make)
		end
		Flow.step(made, step, now, things)
		watch()
		local count = math.min(#made.cars, 43)
		local block = buffer.create(8 + count * 20)
		buffer.writef64(block, 0, now)
		for i = 1, count do
			local c, o = made.cars[i], 8 + (i - 1) * 20
			local yaw = math.atan2(-c.facing.X, -c.facing.Z) % (2 * math.pi)
			buffer.writeu8(block, o, c.id)
			buffer.writeu8(block, o + 1, number[c.kind])
			buffer.writeu8(block, o + 2, c.paint)
			buffer.writeu8(
				block,
				o + 3,
				(if c.brake then 1 else 0)
					+ (if c.blink < 0 then 2 elseif c.blink > 0 then 4 else 0)
					+ (if c.horn then 8 else 0)
					+ (if c.school == 2 then 16 elseif c.school == 1 then 32 else 0)
			)
			buffer.writef32(block, o + 4, c.position.X)
			buffer.writef32(block, o + 8, c.position.Y)
			buffer.writef32(block, o + 12, c.position.Z)
			buffer.writeu16(block, o + 16, math.floor(yaw / (2 * math.pi) * 65535))
			buffer.writei8(
				block,
				o + 18,
				math.clamp(math.round(math.asin(c.facing.Y) * 200), -127, 127)
			)
			buffer.writeu8(block, o + 19, math.clamp(math.round(c.v * 2), 0, 255))
		end
		Net.Traffic:FireAllClients(block)
	end)
end

function Traffic.report(): string
	if not flow then
		return "none"
	end
	local out = {}
	for _, c in flow.cars do
		table.insert(
			out,
			`{c.id} {c.kind} {c.lane} {math.round(c.v * 0.28 * 2.237)} mph{if c.stuck > 0
				then " standing " .. math.round(c.stuck)
				else ""}`
		)
	end
	return #flow.cars .. " cars: " .. table.concat(out, "; ")
end

return Traffic
