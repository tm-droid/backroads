--!strict
-- Drivers hold the wheel: both hands on the rim, sliding round it in a big turn, the right one off to
-- the lever for each gear change. Every player's side does this for the cars near it.
local Rig = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Drive.Rig)
local Specs = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Drive.Specs)
local Players = game:GetService("Players")
local Visuals = require(script.Parent.Visuals)

local Hands = {}
type Grip = {
	human: Humanoid,
	left: IKControl,
	right: IKControl,
	leftAt: Attachment,
	rightAt: Attachment,
	gear: number,
	reach: number, -- seconds left of a gear change
	away: number, -- 0 on the wheel, 1 on the lever
}
-- Where our own hands hold on, for the arms seen from the inside: x across the rim, y along it, z to the driver
Hands.hold = {} :: { [string]: CFrame }
Hands.away = 0
local grips: { [Visuals.Car]: Grip } = {}
local NEAR = 90
local X = Vector3.new(1, 0, 0)
local HOLD = math.rad(75) -- how far a hand follows the rim before it slides
local RIM = 0.66 -- studs, used until the model says

-- Wings and capes would stick out through the roof, so they stay off while in a car
local BULKY = {
	[Enum.AccessoryType.Back] = true,
	[Enum.AccessoryType.Shoulder] = true,
	[Enum.AccessoryType.Waist] = true,
	[Enum.AccessoryType.Front] = true,
	[Enum.AccessoryType.Unknown] = true,
}
local function strip(body: Instance?, off: boolean)
	for _, a in body and body:GetChildren() or {} do
		local handle = a:IsA("Accessory") and BULKY[a.AccessoryType] and a:FindFirstChild("Handle")
		if handle then
			for _, p in handle:GetDescendants() do
				if p:IsA("ParticleEmitter") or p:IsA("Trail") or p:IsA("Beam") then
					(p :: any).Enabled = not off
				end
			end
			(handle :: BasePart).Transparency = if off then 1 else 0
		end
	end
end

-- Tall hair and hats are pressed down until they fit under the roof
local HEADWEAR = { [Enum.AccessoryType.Hair] = true, [Enum.AccessoryType.Hat] = true }
local function fit(car: Visuals.Car, body: Instance)
	local top = Rig.point(Vector3.new(0, 0, Rig.Layouts[car.kind].roof - 0.012)).Y
	local roof = car.root.CFrame * car.origin * Vector3.new(0, top, 0)
	local up = car.root.CFrame.UpVector
	for _, a in body:GetChildren() do
		local handle = a:IsA("Accessory")
			and HEADWEAR[a.AccessoryType]
			and a:FindFirstChild("Handle")
		if handle and handle:IsA("BasePart") and not handle:GetAttribute("Full") then
			local tall = math.abs(handle.CFrame.UpVector:Dot(up)) * handle.Size.Y
			-- Worn at a tilt, its width and depth stand up as well
			local lean = math.abs(handle.CFrame.RightVector:Dot(up)) * handle.Size.X
				+ math.abs(handle.CFrame.LookVector:Dot(up)) * handle.Size.Z
			local over = (handle.Position - roof):Dot(up) + (tall + lean) / 2
			if over > 0 then
				handle:SetAttribute("Full", handle.Size)
				-- The middle stays where it is, so half of what is taken off comes off the top
				local keep = math.clamp(1 - 2 * over / tall, 0.35, 1)
				handle.Size *= Vector3.new(1, keep, 1)
				-- Older hats are drawn by a mesh inside a plain block
				local mesh = handle:FindFirstChildOfClass("SpecialMesh")
				if mesh then
					mesh:SetAttribute("Full", mesh.Scale)
					mesh.Scale *= Vector3.new(1, keep, 1)
				end
				-- and whatever is still too high is let down
				local rest = (handle.Position - roof):Dot(up) + (tall * keep + lean) / 2
				local weld = handle:FindFirstChild("AccessoryWeld")
				if rest > 0 and weld and weld:IsA("Weld") and weld.Part1 then
					local down = weld.Part1.CFrame:VectorToObjectSpace(up * -rest)
					weld:SetAttribute("Full", weld.C1)
					weld.C1 = CFrame.new(down) * weld.C1
				end
			end
		end
	end
end
local function unfit(body: Instance?)
	for _, p in body and body:GetDescendants() or {} do
		local full = p:GetAttribute("Full")
		if full and p:IsA("BasePart") then
			p.Size = full
		elseif full and p:IsA("SpecialMesh") then
			p.Scale = full
		elseif full and p:IsA("Weld") then
			p.C1 = full
		end
		if full then
			p:SetAttribute("Full", nil)
		end
	end
end

local function control(human: Humanoid, side: string, root: BasePart): (IKControl?, Attachment)
	local body = human.Parent :: Model
	local target = Instance.new("Attachment")
	target.Name = side .. "Hand"
	target.Parent = root
	local shoulder, hand =
		body:FindFirstChild(side .. "UpperArm"), body:FindFirstChild(side .. "Hand")
	if not (shoulder and hand) then
		return nil, target -- an old six-part body has no elbows to bend
	end
	local ik = Instance.new("IKControl")
	ik.Name = "Wheel" .. side
	ik.Type = Enum.IKControlType.Transform
	ik.ChainRoot, ik.EndEffector, ik.Target = shoulder, hand, target
	ik.SmoothTime = 0.05
	ik.Parent = human
	return ik, target
end

local function drop(car: Visuals.Car)
	local g = grips[car]
	if g then
		strip(g.human.Parent, false)
		unfit(g.human.Parent)
		for _, o in { g.left, g.right, g.leftAt, g.rightAt } :: { Instance } do
			o:Destroy()
		end
		grips[car] = nil
	end
end

local function take(car: Visuals.Car, human: Humanoid): Grip?
	local left, leftAt = control(human, "Left", car.root)
	local right, rightAt = control(human, "Right", car.root)
	if not (left and right) then
		leftAt:Destroy()
		rightAt:Destroy()
		return nil
	end
	local g = {
		human = human,
		left = left,
		right = right,
		leftAt = leftAt,
		rightAt = rightAt,
		gear = car.feed.gear,
		reach = 0,
		away = 0,
	}
	grips[car] = g
	strip(human.Parent, true)
	-- Once the body has settled into the seat
	task.delay(1.2, function()
		if grips[car] == g and human.Parent then
			fit(car, human.Parent)
		end
	end)
	return g
end

-- The rim's size, from the model itself
local function radius(car: Visuals.Car): number
	local known = car.smooth.rim
	if known then
		return known
	end
	local r = RIM
	for _, w in car.movers.SteeringWheel.welds do
		local size = (w.weld.Part1 :: BasePart).Size
		r = math.max(r, size.X / 2 - 0.05)
	end
	car.smooth.rim = r
	return r
end

function Hands.step(dt: number)
	local eye = workspace.CurrentCamera.CFrame.Position
	for car in grips do
		if not Visuals.cars[car.model] then
			drop(car)
		end
	end
	for model, car in Visuals.cars do
		local seat = model:FindFirstChild("Seat1") :: Seat?
		local human = seat and seat.Occupant
		local g = grips[car]
		local wheel = car.movers.SteeringWheel
		if g and (g.human ~= human or not g.left.Parent) then
			drop(car)
			g = nil :: any
		end
		if not (human and wheel and car.ready) or (car.root.Position - eye).Magnitude > NEAR then
			if g then
				drop(car)
			end
			continue
		end
		g = g or take(car, human) :: any
		if not g then
			continue
		end
		local spec, f = Specs[car.kind], car.feed
		local angle = f.steer * spec.maxSteer * spec.steerRatio
		local r = radius(car)
		-- Face of the wheel: x to the right, y up the rim, z towards the driver
		local face = CFrame.fromMatrix(wheel.pivot, X, X:Cross(wheel.axis))
		local function rim(side: number): CFrame
			-- Follow the rim, then let it slide through the fingers
			local held = HOLD * math.tanh(angle / HOLD)
			local at = (if side < 0 then math.rad(168) else math.rad(12)) - held
			local spot = Vector3.new(math.cos(at) * r, math.sin(at) * r, 0.08)
			-- Fingers point away over the rim, thumbs up, wrists dropped a little
			return face
				* CFrame.new(spot)
				* CFrame.Angles(0, 0, -held * 0.8)
				* CFrame.Angles(math.rad(105), 0, 0)
				* CFrame.new(side * 0.10, 0.06, 0)
		end
		if human.Parent == Players.LocalPlayer.Character then
			for name, side in { Left = -1, Right = 1 } do
				local held = HOLD * math.tanh(angle / HOLD)
				local at = (if side < 0 then math.rad(170) else math.rad(10)) - held
				local out = Vector3.new(math.cos(at), math.sin(at), 0)
				local up = Vector3.new(0, 0, 1):Cross(out) * side
				Hands.hold[name] = face
					* CFrame.fromMatrix(out * r, out * side, up, Vector3.new(0, 0, 1))
			end
			Hands.away = g.away
		end
		if f.gear ~= g.gear then
			g.gear = f.gear
			if car.movers.GearLever and f.gear ~= 0 then
				g.reach = 0.55
			end
		end
		g.reach = math.max(0, g.reach - dt)
		g.away += ((if g.reach > 0 then 1 else 0) - g.away) * (1 - math.exp(-14 * dt))
		local right = rim(1)
		local lever = car.movers.GearLever
		if lever and g.away > 0.01 then
			local moved = lever.at or CFrame.identity
			local knob = lever.pivot
			for _, w in lever.welds do
				knob = Vector3.new(
					knob.X,
					math.max(knob.Y, w.rest.Y + (w.weld.Part1 :: BasePart).Size.Y / 2),
					knob.Z
				)
			end
			local over = moved
				* CFrame.new(knob + Vector3.new(0, 0.10, 0.1))
				* CFrame.Angles(math.rad(70), 0, 0)
			right = right:Lerp(over, g.away)
			if human.Parent == Players.LocalPlayer.Character then
				-- Palm down on the knob, thumb towards the driver's side
				local top = moved * CFrame.new(knob - Vector3.new(0, 0.05, 0))
				Hands.hold.Right = Hands.hold.Right:Lerp(
					CFrame.fromMatrix(top.Position, X:Cross(-Vector3.zAxis), -X, Vector3.zAxis),
					g.away
				)
			end
		end
		g.leftAt.CFrame, g.rightAt.CFrame = car.origin * rim(-1), car.origin * right
	end
end

return Hands
