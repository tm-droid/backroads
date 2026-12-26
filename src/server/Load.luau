--!strict
--[[
What a job looks like: someone waiting at the kerb who then sits in the car, parcels on the seats or in the bed, a dead
car on the hook. `show` is told how the job stands and puts that right, so it can be called at any time.
client/Tow.luau draws the car on the hook, client/Parking.luau the one still waiting at the roadside.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local County = require(ReplicatedStorage.Shared.County)
local Paints = require(ReplicatedStorage.Shared.Paints)
local Rig = require(ReplicatedStorage.Shared.Drive.Rig)
local Specs = require(ReplicatedStorage.Shared.Drive.Specs)
local Vehicles = require(script.Parent.Vehicles)

local Load = {}
local STUD = 0.28
type Shown = {
	person: Instance?,
	seat: Seat?,
	car: Model?,
	boxes: { Instance },
	wreck: Model?,
	job: number?,
}
local shown: { [Player]: Shown } = {}

local sites = {}
for _, site in County.load().sites do
	sites[site.id] = site
end

local rgb = Color3.fromRGB
-- Which of the townspeople (models/people.py) each passenger is
local FACES = {
	["Mrs. Harlan"] = "Ruth",
	["Mr. Okafor"] = "Okafor",
	["Old Joe"] = "Joe",
	Walt = "Joe",
	Dale = "Dale",
	Ruth = "Ruth",
	Tess = "Tess",
	Priya = "Priya",
	Marisol = "Nia",
	Ben = "Ken",
}

-- Beside the stop, on the side of the building, looking at the car
local function kerb(id: string, away: number): CFrame?
	local site = sites[id]
	if not site then
		return nil
	end
	local u, v = (site.u0 + site.u1) / 2, site.v1 / 2
	local stop = Vector3.new(site.stop.x, site.stop.y, site.stop.z)
	local house =
		Vector3.new(site.x + site.ux * u + site.vx * v, stop.Y, site.z + site.uz * u + site.vz * v)
	local way = if (house - stop).Magnitude > 1 then (house - stop).Unit else Vector3.xAxis
	local spot = stop + way * away / STUD
	local hit = workspace:Raycast(spot + Vector3.yAxis * 30, Vector3.yAxis * -80)
	if hit then
		spot = hit.Position
	end
	return CFrame.lookAt(spot, spot - way)
end

local function stand(s: Shown, id: string, name: string, hail: boolean)
	local at = kerb(id, 3.4)
	if not at then
		return
	end
	local home = workspace:FindFirstChild("Waiting")
	if not home then
		home = Instance.new("Folder");
		(home :: Folder).Name = "Waiting"
		(home :: Folder).Parent = workspace
	end
	local place = Instance.new("Configuration")
	place.Name = name
	place:SetAttribute("At", at)
	place:SetAttribute("Who", FACES[name] or "Dale")
	place:SetAttribute("Hail", hail)
	place.Parent = home
	s.person = place
end

-- Kilos the car feels: carried by its body at a point (metres, model space), and rolling along behind
local function weigh(record: Vehicles.Record, on: number, at: Vector3, trail: number)
	record.model:SetAttribute("CargoAt", at)
	record.model:SetAttribute("Cargo", on)
	record.model:SetAttribute("Trail", trail)
end

local function sit(s: Shown, record: Vehicles.Record, name: string)
	for i = 2, #record.seats do
		local seat = record.seats[i]
		if not seat.Occupant then
			seat.Disabled = true -- nobody else sits down there meanwhile
			s.seat, s.car = seat, record.model
			record.model:SetAttribute("RiderSeat", i)
			record.model:SetAttribute("Rider", FACES[name] or "Dale")
			weigh(record, 75, Rig.Layouts[record.kind].seats[i], 0)
			return
		end
	end
end

-- Parcels: size in metres, and where they stand in cars and in the pickup's bed (from the floor or the seat up)
local PARCELS = {
	Vector3.new(0.42, 0.34, 0.30),
	Vector3.new(0.36, 0.30, 0.24),
	Vector3.new(0.30, 0.30, 0.18),
	Vector3.new(0.46, 0.26, 0.22),
	Vector3.new(0.28, 0.22, 0.20),
	Vector3.new(0.32, 0.26, 0.12),
}
local BED = { Pickup = { y = -0.72, z = 0.745 }, Van = { y = -0.9, z = 0.675 } }
local function parcels(s: Shown, record: Vehicles.Record, count: number)
	local bed = (BED :: any)[record.kind]
	local layout = Rig.Layouts[record.kind]
	local origin = Rig.centre(Specs[record.kind]):Inverse() -- the model's own zero, seen from the root part
	local floor = if bed then Vector3.new(0, bed.y, bed.z) else layout.seats[3]
	weigh(record, 9 * math.min(count, #PARCELS), Vector3.new(0, floor.Y, floor.Z), 0)
	for i = 1, math.min(count, #PARCELS) do
		local size = PARCELS[i]
		local at: Vector3
		if bed then
			at = Vector3.new(
				((i - 1) % 3 - 1) * 0.47,
				bed.y - (i - 1) // 3 * 0.42,
				bed.z + size.Z / 2
			)
		else
			-- Three on each back seat, one on another
			local seat = layout.seats[3 + (i - 1) % 2]
			local low = 0
			for below = i - 2, 1, -2 do
				low += PARCELS[below].Z
			end
			at = Vector3.new(seat.X, seat.Y + 0.06, seat.Z + 0.03 + low + size.Z / 2)
		end
		local box = Instance.new("Part")
		box.Name, box.Size = "Parcel", Rig.size(size)
		box.Material, box.Color = Enum.Material.Cardboard, rgb(168 - i * 5, 128 - i * 4, 88 - i * 3)
		local tape = Instance.new("Part")
		tape.Name, tape.Size = "Tape", Rig.size(Vector3.new(0.05, size.Y + 0.002, size.Z + 0.002))
		tape.Material, tape.Color = Enum.Material.SmoothPlastic, rgb(186, 152, 104)
		local label = Instance.new("Part")
		label.Name, label.Size = "Label", Rig.size(Vector3.new(0.10, 0.07, size.Z + 0.003))
		label.Material, label.Color = Enum.Material.SmoothPlastic, rgb(232, 230, 222)
		for part, offset in
			{
				[box] = Vector3.zero,
				[tape] = Vector3.zero,
				[label] = Vector3.new(size.X * 0.28, 0, 0),
			}
		do
			part.CanCollide, part.CanQuery, part.CanTouch, part.Massless = false, false, false, true
			local weld = Instance.new("Weld")
			weld.Part0, weld.Part1 = record.root, part
			weld.C0 = origin
				* CFrame.new(Rig.point(at))
				* CFrame.Angles(0, math.rad((i * 37) % 11 - 5), 0)
				* CFrame.new(Rig.point(offset))
			weld.Parent = part
			part.Parent = record.model
			table.insert(s.boxes, part)
		end
	end
end

local function clear(s: Shown)
	if s.person then
		s.person:Destroy()
		s.person = nil
	end
	if s.seat and s.car then
		s.seat.Disabled = false
		s.car:SetAttribute("Rider", nil)
		s.seat, s.car = nil, nil
	end
	for _, box in s.boxes do
		box:Destroy()
	end
	table.clear(s.boxes)
	if s.wreck then
		s.wreck:Destroy()
		s.wreck = nil
	end
end

local WRECKS = { "Sedan", "Hatchback", "Sedan" }
-- job is nil when there is none. `done` is the job just finished, so that a passenger is seen getting out
function Load.show(player: Player, job: any?, done: any?)
	local s = shown[player] or { person = nil, boxes = {}, wreck = nil, job = nil }
	shown[player] = s
	clear(s)
	local record = Vehicles.owned(player)
	if record then
		record.model:SetAttribute("Towing", nil)
		record.model:SetAttribute("TowColour", nil)
		weigh(record, 0, Vector3.zero, 0)
	end
	local now = job or done
	if not now then
		return
	end
	local name = string.match(now.title, "^Drive (.-) to ") or "Passenger"
	if now.kind == "ride" then
		if done then
			stand(s, done.stops[#done.stops].place, name, false)
			local left = s.person
			task.delay(45, function()
				if left and s.person == left then
					left:Destroy()
					s.person = nil
				end
			end)
		elseif job.at == 1 then
			stand(s, job.stops[1].place, name, true)
		elseif record then
			sit(s, record, name)
		end
	elseif job and now.kind == "mail" and record and job.at > 1 then
		parcels(s, record, #job.stops - job.at + 1)
	elseif job and now.kind == "tow" then
		local kind = WRECKS[job.id % #WRECKS + 1]
		local shelf = ReplicatedStorage:FindFirstChild("Models")
		if not (shelf and shelf:FindFirstChild(kind .. "Low")) then
			kind = "Sedan"
		end
		local paint = Paints[job.id % #Paints + 1]
		if job.at == 1 then
			local at = kerb(job.stops[1].place, 6)
			local home = workspace:FindFirstChild("Parked")
			if at and home then
				local wreck = Instance.new("Model")
				wreck.Name = kind
				wreck:SetAttribute("At", at * CFrame.Angles(0, math.rad(90), 0))
				wreck:SetAttribute("Colour", paint)
				wreck.Parent = home
				s.wreck = wreck
			end
		elseif record then
			record.model:SetAttribute("TowColour", paint)
			record.model:SetAttribute("Towing", kind)
			-- Part of its weight hangs on the hook, about what a half-ton truck can take there; the rest rolls behind
			local mass = Specs[kind].mass
			weigh(record, mass * 0.35, Vector3.new(0, -Rig.HOOK.back, Rig.HOOK.up), mass * 0.65)
		end
	end
end

function Load.leave(player: Player)
	local s = shown[player]
	if s then
		clear(s)
		shown[player] = nil
	end
end

return Load
