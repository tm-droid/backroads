--!strict
-- Makes cars, seats people in them, and checks what drivers report.
local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Drive = ReplicatedStorage.Shared.Drive
local Cabin = require(Drive.Cabin)
local Rig = require(Drive.Rig)
local Specs = require(Drive.Specs)
local Net = require(ReplicatedStorage.Shared.Net)

local Vehicles = {}
export type Record = {
	model: Model,
	root: BasePart,
	kind: string,
	owner: Player?,
	seats: { Seat },
	cabin: Cabin.State,
	fuel: number,
	still: number,
	at: Vector3,
	driven: number, -- metres since it was made
	velocity: Vector3,
	braking: number, -- share of the last metres spent on the brakes
	seen: number, -- metres already counted as wear
	filledAt: number,
}
local records: { [Model]: Record } = {}
Vehicles.records = records
-- Called with how much speed a car lost in one step (m/s), and with how hard it is being thrown about (m/s2)
Vehicles.onKnock = nil :: ((Record, number) -> ())?
Vehicles.onSway = nil :: ((Record, number, number) -> ())?
local folder = Instance.new("Folder")
folder.Name = "Vehicles"
folder.Parent = workspace

-- Slippery against ground and rails, so that a bumper on a bank slides off it instead of holding the car there
local BODY = PhysicalProperties.new(1, 0.12, 0.1, 20, 1)

-- The low part of a bumper passes over the ground and still hits cars, walls and trees. The road's slabs carry only the
-- wheels, which feel for them by themselves: a body would catch on their square edges, where the eye sees a soft bank.
-- On its side or roof a car lies on the ground just under them. A bridge has no ground, so its slabs hold everything.
for _, name in { "Ground", "Slab", "Bumper", "Body", "Traffic" } do
	PhysicsService:RegisterCollisionGroup(name)
end
PhysicsService:CollisionGroupSetCollidable("Ground", "Bumper", false)
PhysicsService:CollisionGroupSetCollidable("Slab", "Bumper", false)
PhysicsService:CollisionGroupSetCollidable("Slab", "Body", false)
PhysicsService:CollisionGroupSetCollidable("Traffic", "Bumper", false)
PhysicsService:CollisionGroupSetCollidable("Traffic", "Body", false)
workspace.Terrain.CollisionGroup = "Ground"
task.spawn(function()
	local floor = workspace:WaitForChild("County"):WaitForChild("Floor")
	for _, slab in floor:GetDescendants() do
		if slab:IsA("BasePart") and slab.Name ~= "Rail" then
			slab.CollisionGroup = if slab:GetAttribute("Span") then "Ground" else "Slab"
		end
	end
end)

local function publish(record: Record)
	record.model:SetAttribute("Cabin", HttpService:JSONEncode(record.cabin))
end

function Vehicles.driver(record: Record): Player?
	local human = record.seats[1].Occupant
	return if human then Players:GetPlayerFromCharacter(human.Parent) else nil
end

function Vehicles.of(player: Player): (Record?, number)
	local human = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local seat = human and human.SeatPart
	if seat then
		for _, record in records do
			local i = table.find(record.seats, seat :: Seat)
			if i then
				return record, i
			end
		end
	end
	return nil, 0
end

local function weightless(character: Model, on: boolean)
	for _, p in character:GetDescendants() do
		if p:IsA("BasePart") then
			-- In a car they are part of it, also for what it runs into
			p.Massless, p.CollisionGroup = on, if on then "Body" else "Default"
		end
	end
end

-- Tall people sink into the seat until their head is clear of the roof lining
local function settle(kind: string, seat: Seat, root: BasePart, character: Model)
	task.wait(0.25) -- the weld and the sitting pose come a moment later
	local head, weld = character:FindFirstChild("Head"), seat:FindFirstChild("SeatWeld")
	if not (head and head:IsA("BasePart") and weld and weld:IsA("Weld")) then
		return
	end
	local origin = root.CFrame * Rig.centre(Specs[kind]):Inverse()
	local over = origin:PointToObjectSpace(head.Position).Y
		+ head.Size.Y / 2
		- (Rig.Layouts[kind].roof - 0.02) / Rig.STUD
	if over > 0 then
		weld.C0 = CFrame.new(0, -over, 0) * weld.C0
	end
end

-- `at` is the ground point between the axles, facing the way the car should.
function Vehicles.spawn(kind: string, at: CFrame, owner: Player?, colour: Color3?): Model
	local spec, layout = Specs[kind], Rig.Layouts[kind]
	local model = Instance.new("Model")
	model.Name = kind
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent -- a car is there for everyone, whole
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Rig.body(spec)
	root.CFrame = at * Rig.centre(spec)
	root.Transparency, root.CanCollide, root.CanQuery, root.CanTouch = 1, false, false, false
	root.CustomPhysicalProperties = BODY
	root.Anchored = true
	root.Parent = model
	model.PrimaryPart = root
	local function attach(part: BasePart, cf: CFrame)
		part.CFrame = at * cf
		part.Transparency, part.Massless, part.Anchored = 1, true, false
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = root, part
		weld.Parent = part
		part.Parent = model
	end
	for _, box in Rig.solids(kind, spec) do
		local part = Instance.new("Part")
		part.Name, part.Size = "Hull", Rig.size(box.size)
		part.CustomPhysicalProperties = BODY
		part.CastShadow = false
		part.CollisionGroup = if box.low then "Bumper" else "Body"
		attach(part, CFrame.new(Rig.point(box.at)))
	end
	local record: Record
	local seats = {}
	for i, p in layout.seats do
		local seat = Instance.new("Seat")
		seat.Name = "Seat" .. i
		seat.Size = Vector3.new(1.4, 0.3, 1.4)
		seat.CanCollide, seat.CanTouch, seat.Disabled = false, false, false
		attach(seat, CFrame.new(Rig.point(p)) * CFrame.Angles(math.rad(8), 0, 0))
		seats[i] = seat
		-- The prompt sits outside the door, where a person would stand
		local door = Instance.new("Attachment")
		door.Name = "Door"
		local out = Rig.point(Vector3.new(math.sign(p.X) * 1.05, p.Y, 0.95))
		door.CFrame = (CFrame.new(Rig.point(p)) * CFrame.Angles(math.rad(8), 0, 0)):Inverse()
			* CFrame.new(out)
		door.Parent = seat
		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText, prompt.ObjectText = if i == 1 then "Drive" else "Get in", spec.name
		prompt.MaxActivationDistance, prompt.HoldDuration, prompt.RequiresLineOfSight = 6, 0, false
		prompt.KeyboardKeyCode = Enum.KeyCode.F
		prompt.Parent = door
		prompt.Triggered:Connect(function(player)
			local human = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
			local free = i ~= 1 or record.owner == nil or record.owner == player
			if human and human.Health > 0 and not seat.Occupant and not seat.Disabled and free then
				seat:Sit(human)
			end
		end)
		seat:GetPropertyChangedSignal("Occupant"):Connect(function()
			prompt.Enabled = seat.Occupant == nil
			local human = seat.Occupant
			local player = human and Players:GetPlayerFromCharacter(human.Parent)
			-- The prompt has asked already, but a changed client can sit down without it
			if human and i == 1 and record.owner and player ~= record.owner then
				human.Sit = false
				return
			end
			if human then
				weightless(human.Parent :: Model, true)
				task.spawn(settle, kind, seat, root, human.Parent :: Model)
			end
			if i == 1 then
				model:SetAttribute("Driver", if player then player.UserId else 0)
				if player then
					root.Anchored = false
					root:SetNetworkOwner(player)
				end
			end
		end)
	end
	record = {
		model = model,
		root = root,
		kind = kind,
		owner = owner,
		seats = seats,
		cabin = Cabin.new(),
		fuel = spec.tank * 0.6,
		still = 0,
		at = root.Position,
		driven = 0,
		velocity = Vector3.zero,
		braking = 0,
		seen = 0,
		filledAt = 0,
	}
	model:SetAttribute("Kind", kind)
	model:SetAttribute("Owner", if owner then owner.UserId else 0)
	model:SetAttribute("Fuel", record.fuel)
	model:SetAttribute("Colour", colour or Color3.fromRGB(92, 18, 26))
	model:SetAttribute("Driver", 0)
	publish(record)
	records[model] = record
	CollectionService:AddTag(model, "Vehicle")
	model.Parent = folder
	return model
end

function Vehicles.fill(record: Record, litres: number)
	record.fuel, record.filledAt = litres, os.clock()
	record.model:SetAttribute("Fuel", litres)
	record.model:SetAttribute("Filled", (record.model:GetAttribute("Filled") or 0) + 1)
end

function Vehicles.remove(model: Model)
	records[model] = nil
	model:Destroy()
end

function Vehicles.record(model: Model): Record?
	return records[model]
end

function Vehicles.owned(player: Player): Record?
	for _, record in records do
		if record.owner == player then
			return record
		end
	end
	return nil
end

local function number(value: any, low: number, high: number): number?
	if type(value) ~= "number" or value ~= value then
		return nil
	end
	return math.clamp(value, low, high)
end

-- steer, engine rpm, throttle, brake, gear, handbrake, fuel left
Net.Telemetry.OnServerEvent:Connect(
	function(player, steer, rpm, throttle, brake, gear, handbrake, fuel)
		local record, seat = Vehicles.of(player)
		if not record or seat ~= 1 then
			return
		end
		local model = record.model
		model:SetAttribute("Steer", number(steer, -1, 1) or 0)
		model:SetAttribute("Rpm", number(rpm, 0, 9000) or 0)
		model:SetAttribute("Throttle", number(throttle, 0, 1) or 0)
		model:SetAttribute("Brake", number(brake, 0, 1) or 0)
		model:SetAttribute("Gear", math.round(number(gear, -1, 6) or 0))
		model:SetAttribute("Handbrake", number(handbrake, 0, 1) or 0)
		-- Fuel only ever goes down here; filling up is the server's business
		local left = number(fuel, 0, record.fuel)
		if left and os.clock() - record.filledAt > 1.5 then -- reports sent before a fill-up would undo it
			record.fuel = left
		end
	end
)

local PASSENGER = {
	window = true,
	door = true,
	radio = true,
	volume = true,
	dome = true,
	glovebox = true,
	rear = true,
	visor = true,
	fan = true,
	temp = true,
	mode = true,
}
Net.Cabin.OnServerEvent:Connect(function(player, action)
	local record, seat = Vehicles.of(player)
	if not record or type(action) ~= "table" or type(action.kind) ~= "string" then
		return
	end
	if seat ~= 1 then
		if not PASSENGER[action.kind] then
			return
		end
		if action.kind == "window" or action.kind == "door" then
			action.index = seat
		end
	end
	local speed = record.root.AssemblyLinearVelocity.Magnitude * Rig.STUD
	if Cabin.apply(record.cabin, action, speed) then
		publish(record)
	end
end)

-- Parked: standing on its wheels on whatever is under them, not where a knock or the driver's computer left it.
-- False if there is nothing under it at all.
local ground = RaycastParams.new()
ground.FilterType, ground.RespectCanCollide = Enum.RaycastFilterType.Exclude, true
local function park(record: Record): boolean
	local root, spec = record.root, Specs[record.kind]
	local base = root.CFrame * Rig.centre(spec):Inverse()
	local skip: { Instance } = { record.model }
	for _, player in Players:GetPlayers() do
		table.insert(skip, player.Character :: any)
	end
	ground.FilterDescendantsInstances = skip
	local feet, found = {}, 0
	for i = 1, 4 do
		local hub = base * Rig.hub(spec, i)
		local hit = workspace:Raycast(hub + Vector3.yAxis * 2, Vector3.yAxis * -9, ground)
		if hit then
			feet[i], found = hit.Position, found + 1
		end
	end
	local over = base.UpVector.Y < 0.7 -- on its side or roof: it stays there until someone rights it
	if found == 0 and not over then
		return false
	end
	root.Anchored, record.still = true, 0
	if over or found < 4 then
		return true
	end
	-- One wheel over an edge: the other three hold it as it is
	if (feet[1] + feet[4] - feet[2] - feet[3]).Magnitude / 4 > 0.7 then
		return true
	end
	local front, rear = (feet[1] + feet[2]) / 2, (feet[3] + feet[4]) / 2
	local left, right = (feet[1] + feet[3]) / 2, (feet[2] + feet[4]) / 2
	local flat = CFrame.lookAt((front + rear) / 2, front, (right - left):Cross(front - rear))
	if (flat.Position - base.Position).Magnitude < 6 then
		root.CFrame = flat * Rig.centre(spec)
	end
	return true
end

local function leave(player: Player)
	local record, i = Vehicles.of(player)
	local character = player.Character
	local human = character and character:FindFirstChildOfClass("Humanoid")
	if not record or not human or not character then
		return
	end
	local side = Rig.Layouts[record.kind].seats[i]
	local out = record.root.CFrame
		* Rig.centre(Specs[record.kind]):Inverse()
		* CFrame.new(Rig.point(Vector3.new(math.sign(side.X) * 1.75, side.Y, 1.05)))
	human.Sit = false
	weightless(character, false)
	task.wait()
	character:PivotTo(out)
	local part = character.PrimaryPart
	if part then
		part.AssemblyLinearVelocity = Vector3.zero
	end
end

Net.Car.OnServerEvent:Connect(function(player, what)
	local record, seat = Vehicles.of(player)
	if what == "leave" then
		if record and record.root.AssemblyLinearVelocity.Magnitude * Rig.STUD < 3 then
			if seat == 1 then
				park(record)
			end
			leave(player)
		end
	elseif
		what == "upright"
		and record
		and seat == 1
		and record.root.AssemblyLinearVelocity.Magnitude < 4
	then
		local _, turn = record.root.CFrame:ToOrientation()
		record.root.CFrame = CFrame.new(record.root.Position + Vector3.yAxis * 3)
			* CFrame.Angles(0, turn, 0)
	end
end)

-- Park cars nobody is driving once they have rolled to a stop.
RunService.Heartbeat:Connect(function(dt)
	for _, record in records do
		local root = record.root
		if root.Anchored then
			continue
		end
		local moved = (root.Position - record.at).Magnitude * Rig.STUD
		record.at = root.Position
		if moved < 5 then
			record.driven += moved
			record.braking += (record.model:GetAttribute("Brake") or 0) * moved
			-- Whatever the driver's own computer says, moving takes at least this much: 2.5 litres in 100 km
			if (record.model:GetAttribute("Rpm") or 0) > 300 then
				record.fuel = math.max(0, record.fuel - moved * 2.5e-5)
			end
		end
		local velocity = root.AssemblyLinearVelocity * Rig.STUD
		local change = velocity - record.velocity
		record.velocity = velocity
		local flat = Vector3.new(change.X, 0, change.Z).Magnitude
		-- Brakes and tyres can't take off more than about 1.2 g, so anything past that was a hit
		if flat - 12 * dt > 2.5 and moved < 5 then
			if Vehicles.onKnock then
				Vehicles.onKnock(record, flat)
			end
		elseif Vehicles.onSway then
			Vehicles.onSway(record, flat / math.max(dt, 1 / 240), dt)
		end
		if Vehicles.driver(record) then
			record.still = 0
		else
			record.still += dt
			if
				record.still > 0.5
				and (root.AssemblyLinearVelocity.Magnitude < 0.6 or record.still > 6)
			then
				park(record)
			end
		end
		if math.abs((record.model:GetAttribute("Fuel") or 0) - record.fuel) > 0.05 then
			record.model:SetAttribute("Fuel", record.fuel)
		end
	end
end)

Players.PlayerRemoving:Connect(function(player)
	local record = Vehicles.owned(player)
	if record then
		Vehicles.remove(record.model)
	end
end)

return Vehicles
