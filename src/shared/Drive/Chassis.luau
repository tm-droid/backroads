--!strict
-- Ties Car.luau to a real assembly: looks for the road under each wheel and pushes the body.
local Car = require(script.Parent.Car)
local Rig = require(script.Parent.Rig)
local Rough = require(script.Parent.Rough)
local Specs = require(script.Parent.Specs)
local Tyre = require(script.Parent.Tyre)

local Chassis = {}
Chassis.__index = Chassis

local BY_MATERIAL: { [Enum.Material]: string } = {
	[Enum.Material.Grass] = "Grass",
	[Enum.Material.LeafyGrass] = "Grass",
	[Enum.Material.Ground] = "Dirt",
	[Enum.Material.Mud] = "Dirt",
	[Enum.Material.Sand] = "Dirt",
	[Enum.Material.Rock] = "Gravel",
	[Enum.Material.Pebble] = "Gravel",
	[Enum.Material.Snow] = "Grass",
	[Enum.Material.Ice] = "Ice",
	[Enum.Material.Glacier] = "Ice",
	[Enum.Material.Concrete] = "Concrete",
}

local LIFT = 0.35 / Rig.STUD -- the ray starts this far above the hub

export type Class = typeof(setmetatable(
	{} :: {
		spec: Specs.Spec,
		state: Car.State,
		root: BasePart,
		origin: CFrame, -- root to model origin
		params: RaycastParams,
		drop: { number }, -- studs each wheel hangs from rest, for the eye
		surface: { string },
		contactAt: { Vector3 },
		grounded: number,
		bumped: { boolean }, -- which wheels are on a patch
		thump: number, -- how hard the last wheel met one, m/s; whoever plays it sets it back to 0
		speed: number, -- m/s forward
		sideways: number,
		push: Vector3, -- m/s2 felt inside, for the camera: right, up, back
		controls: Car.Controls,
		assists: Car.Assists,
		weather: Tyre.Weather,
		condition: Car.Condition,
		cargo: { on: number, trail: number, at: Vector3 }, -- kilos, and where in metres from the model's origin
	},
	Chassis
))

function Chassis.new(kind: string, root: BasePart, ignore: { Instance }): Class
	local spec = Specs[kind]
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = true
	return setmetatable({
		spec = spec,
		state = Car.new(spec),
		root = root,
		origin = Rig.centre(spec):Inverse(),
		params = params,
		drop = { 0, 0, 0, 0 },
		surface = { "Tarmac", "Tarmac", "Tarmac", "Tarmac" },
		contactAt = { Vector3.zero, Vector3.zero, Vector3.zero, Vector3.zero },
		grounded = 0,
		bumped = { false, false, false, false },
		thump = 0,
		speed = 0,
		sideways = 0,
		push = Vector3.zero,
		controls = {
			throttle = 0,
			brake = 0,
			clutch = 0,
			handbrake = 1,
			steer = 0,
			starter = false,
			ignition = false,
		},
		assists = { abs = true, traction = true, autoClutch = true, autoGears = true },
		weather = { wet = 0, snow = 0 },
		condition = { engine = 1, brakes = 1, tyres = 1 },
		cargo = { on = 0, trail = 0, at = Vector3.zero },
	}, Chassis)
end

function Chassis.surfaceOf(hit: RaycastResult): string
	return hit.Instance:GetAttribute("Surface") or BY_MATERIAL[hit.Material] or "Tarmac"
end

-- How far the wheel sits from rest, in studs, and what it touches.
function Chassis.feel(self: Class, base: CFrame, i: number): (number?, RaycastResult?)
	local spec = self.spec
	local up = base.UpVector
	local start = base * Rig.hub(spec, i) + up * LIFT
	local reach = LIFT + (spec.radius + spec.travel) / Rig.STUD
	local hit = workspace:Raycast(start, -up * reach, self.params)
	if hit then
		return LIFT + spec.radius / Rig.STUD - hit.Distance, hit
	end
	return nil, nil
end

function Chassis.step(self: Class, dt: number)
	local root, spec = self.root, self.spec
	local base = root.CFrame * self.origin
	local contacts: { Car.Contact } = {}
	local ahead: { Vector3 }, aside: { Vector3 }, normals: { Vector3 }, points: { Vector3 } =
		{}, {}, {}, {}
	self.grounded = 0
	for i = 1, 4 do
		local rise, hit = self:feel(base, i)
		if rise and hit then
			local normal = hit.Normal
			local forward = (base.LookVector - normal * base.LookVector:Dot(normal)).Unit
			local right = forward:Cross(normal)
			local v = root:GetVelocityAtPosition(hit.Position)
			if hit.Instance.Anchored == false then
				v -= hit.Instance:GetVelocityAtPosition(hit.Position)
			end
			local surface = Chassis.surfaceOf(hit)
			local at, over = hit.Position * Rig.STUD, v * Rig.STUD
			local high, quick = Rough.under(surface, at.X, at.Z, over.X, over.Z)
			local patch = surface == "Tarmac" and Rough.patch(at.X, at.Z) or 0
			if patch > 0.22 and not self.bumped[i] then
				self.bumped[i], self.thump = true, math.max(self.thump, over.Magnitude)
			elseif patch <= 0 then
				self.bumped[i] = false
			end
			contacts[i] = {
				touching = true,
				compression = rise * Rig.STUD + high,
				rate = -v:Dot(normal) * Rig.STUD + quick,
				forward = v:Dot(forward) * Rig.STUD,
				right = v:Dot(right) * Rig.STUD,
				surface = surface,
			}
			ahead[i], aside[i], normals[i], points[i] = forward, right, normal, hit.Position
			self.contactAt[i], self.surface[i] = hit.Position, contacts[i].surface
			self.grounded += 1
			self.drop[i] = -rise -- on the ground you see; the unevenness only moves the body
		else
			contacts[i] = {
				touching = false,
				compression = -spec.travel,
				rate = 0,
				forward = self.speed,
				right = 0,
				surface = "Tarmac",
			}
			self.drop[i] = spec.travel / Rig.STUD
		end
	end

	local forces = Car.step(
		spec,
		self.state,
		self.controls,
		self.assists,
		self.weather,
		self.condition,
		contacts,
		dt
	)
	-- Newtons to impulses in studs, for whatever mass Roblox gives the body
	local scale = root.AssemblyMass / spec.mass / Rig.STUD * dt
	local total = Vector3.zero
	for i, f in forces do
		if contacts[i].touching then
			local impulse = (ahead[i] * f.forward + aside[i] * f.right + normals[i] * f.up) * scale
			root:ApplyImpulseAtPosition(impulse, points[i])
			total += impulse
		end
	end
	local velocity = root.AssemblyLinearVelocity
	local through = velocity.Magnitude
	if through > 0.1 then
		local air = velocity.Unit * Car.drag(spec, through * Rig.STUD) * scale
		root:ApplyImpulse(air)
		total += air
	end
	-- Passengers, parcels, a car on the hook
	local cargo = self.cargo
	if cargo.on + cargo.trail > 0 then
		local along, other = Car.share(spec, cargo.on, cargo.trail)
		local felt = base:VectorToObjectSpace(total)
		local back =
			base:VectorToWorldSpace(Vector3.new(-felt.X * other, -felt.Y * other, -felt.Z * along))
		root:ApplyImpulseAtPosition(back, base * Rig.point(cargo.at))
		total += back
	end
	self.speed = velocity:Dot(base.LookVector) * Rig.STUD
	self.sideways = velocity:Dot(base.RightVector) * Rig.STUD
	self.push = base:VectorToObjectSpace(total / root.AssemblyMass / math.max(dt, 1e-3)) * Rig.STUD
end

return Chassis
