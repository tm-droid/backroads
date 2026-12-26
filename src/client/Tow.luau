--!strict
-- A dead car on the hook: front wheels off the ground, trailing behind the truck on its rear ones. Drawn by every player
-- from the truck's own attributes (server/Load.luau).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Models = require(Shared.Models)
local Rig = require(Shared.Drive.Rig)
local Specs = require(Shared.Drive.Specs)
local Visuals = require(script.Parent.Visuals)

local Tow = {}
local STUD = 0.28
local BACK, LIFT = Rig.HOOK.back, Rig.HOOK.up

type Piece = { part: BasePart, rest: CFrame, wheel: boolean, pivot: Vector3 }
type Load = {
	kind: string,
	model: Model,
	pieces: { Piece },
	rear: Vector3,
	roll: number,
	at: CFrame?, -- where it is now
}
local loads: { [Model]: Load } = {}
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local function build(kind: string, colour: any, rear: Vector3): Load?
	local template = Models.get(kind .. "Low")
	if not template then
		return nil
	end
	local model, pieces = Instance.new("Model"), {}
	model.Name = "Towed"
	for _, p in template:GetDescendants() do
		if p:IsA("BasePart") then
			local part = p:Clone()
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
			if part.Name == "Paint" and typeof(colour) == "Color3" then
				part.Color = colour
			end
			part.Parent = model
			table.insert(pieces, {
				part = part,
				rest = p.CFrame,
				wheel = string.sub(p:GetAttribute("Move") or "", 1, 7) == "Wheel_R",
				pivot = p:GetAttribute("Pivot") or Vector3.zero,
			})
		end
	end
	Models.soil(model, 0.4)
	-- The bar and strap between them
	for _, x in { -0.42, 0.42 } do
		local bar = Instance.new("Part")
		bar.Anchored, bar.CanCollide, bar.CanQuery, bar.CanTouch = true, false, false, false
		bar.Size = Vector3.new(0.07, 0.07, 1.1) / STUD
		bar.Color, bar.Material = Color3.fromRGB(150, 118, 30), Enum.Material.Metal
		bar.Parent = model
		table.insert(pieces, {
			part = bar,
			rest = CFrame.new(Vector3.new(x, 0.28, -Specs[kind].wheelbase / 2 - 0.75) / STUD),
			wheel = false,
			pivot = Vector3.zero,
		})
	end
	model.Parent = workspace.CurrentCamera
	return { kind = kind, model = model, pieces = pieces, rear = rear, roll = 0 }
end

function Tow.step(_dt: number)
	for owner, load in loads do
		if not Visuals.cars[owner] or owner:GetAttribute("Towing") ~= load.kind then
			load.model:Destroy()
			loads[owner] = nil
		end
	end
	for owner, car in Visuals.cars do
		local kind = owner:GetAttribute("Towing")
		if type(kind) ~= "string" or not car.ready then
			continue
		end
		local base = car.root.CFrame * car.origin
		local hook = base * Vector3.new(0, LIFT / STUD, BACK / STUD)
		local long = Specs[kind].wheelbase / STUD
		local load = loads[owner]
		if not load or (load.rear - hook).Magnitude > long * 3 then
			if load then
				load.model:Destroy()
			end
			load = build(kind, owner:GetAttribute("TowColour"), hook - base.LookVector * long)
			if not load then
				continue
			end
			loads[owner] = load
		end
		-- The rear axle follows where the hook pulls it, as a trailer does
		params.FilterDescendantsInstances = { owner, workspace.CurrentCamera }
		local flat = (hook - load.rear) * Vector3.new(1, 0, 1)
		local rear = hook - flat.Unit * long
		-- The road under it, not the roof of a car it stands next to: no higher than a steep hill could put it
		local slope = 0.3 * (long + BACK / STUD)
		local hit = workspace:Raycast(
			Vector3.new(rear.X, base.Y + slope, rear.Z),
			Vector3.yAxis * -2 * slope,
			params
		)
		local y = if hit then hit.Position.Y else base.Y
		if hit and hit.Instance:FindFirstAncestorOfClass("Model") and y > base.Y + 1.5 then
			y = base.Y
		end
		rear = Vector3.new(rear.X, y, rear.Z)
		load.roll += (rear - load.rear):Dot(flat.Unit) * STUD / 0.3
		load.rear = rear
		local at = CFrame.lookAt((hook + rear) / 2, hook + (hook - rear))
		load.at = at
		local parts, places = {}, {}
		for i, p in load.pieces do
			parts[i] = p.part
			places[i] = if p.wheel
				then at * CFrame.new(p.pivot) * CFrame.Angles(-load.roll, 0, 0) * CFrame.new(
					-p.pivot
				) * p.rest
				else at * p.rest
		end
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- Every car on a hook, for the mirrors
function Tow.each(see: (kind: string, at: CFrame, colour: Color3?) -> ())
	for owner, load in loads do
		if load.at then
			see(load.kind, load.at, owner:GetAttribute("TowColour") :: Color3?)
		end
	end
end

return Tow
