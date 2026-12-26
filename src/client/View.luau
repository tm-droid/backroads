--!strict
-- The camera in a car: from the driver's eyes, or from behind. The head moves with the car's forces.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Rig = require(ReplicatedStorage:WaitForChild("Shared").Drive.Rig)
local Driver = require(script.Parent.Driver)
local Arms = require(script.Parent.Arms)
local Hands = require(script.Parent.Hands)
local Visuals = require(script.Parent.Visuals)

local View = {}
View.inside = true
View.yaw, View.pitch = 0, -0.04
View.busy = false -- a sheet of paper is open, so the mouse points instead of looking
View.free = nil :: CFrame? -- a camera fixed to the car, for pictures
local head, headSpeed = Vector3.zero, Vector3.zero
local chase = CFrame.identity
local orbit = Vector2.new(0, -0.16)
local idle = 0
local was: Visuals.Car? = nil

local function hideHead(hide: boolean)
	local character = Players.LocalPlayer.Character
	if not character then
		return
	end
	for _, p in character:GetDescendants() do
		if p:IsA("BasePart") then
			-- Legs stay, as you would see your own. The arms are modelled ones when those are ready
			local arm = p.Name:find("Arm") or p.Name:find("Hand")
			local up = p.Name == "Head"
				or (arm ~= nil and Arms.shown)
				or p.Name == "UpperTorso"
				or p.Name == "LowerTorso"
				or p.Name == "Torso"
				or p:FindFirstAncestorOfClass("Accessory") ~= nil
			p.LocalTransparencyModifier = if hide and up then 1 else 0
		end
	end
end

function View.step(dt: number)
	local camera = workspace.CurrentCamera
	local car = Driver.ride
	if View.free and car then
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = car.root.CFrame * car.origin * View.free
		hideHead(false)
		return
	end
	if car ~= was then
		was = car
		if car then
			camera.CameraType = Enum.CameraType.Scriptable
			View.yaw, View.pitch, head, headSpeed = 0, -0.04, Vector3.zero, Vector3.zero
			chase = car.root.CFrame
		else
			camera.CameraType, camera.FieldOfView = Enum.CameraType.Custom, 70
			UserInputService.MouseBehavior, UserInputService.MouseIconEnabled =
				Enum.MouseBehavior.Default, true
			hideHead(false)
		end
	end
	if not car then
		return
	end
	UserInputService.MouseBehavior = if View.busy
		then Enum.MouseBehavior.Default
		else Enum.MouseBehavior.LockCenter
	UserInputService.MouseIconEnabled = View.busy
	local base = car.root.CFrame * car.origin
	if View.inside then
		hideHead(true)
		-- The neck is a soft spring: the head lags when the car speeds up, brakes, turns or hits a bump
		local push = if car.live then car.chassis.push else Vector3.zero
		local felt = Vector3.new(push.X, push.Y - 9.81, push.Z)
		local pull = Vector3.new(-felt.X * 1.0, -felt.Y * 0.35, -felt.Z * 1.0)
		local steps = math.max(1, math.ceil(dt * 120))
		for _ = 1, steps do
			headSpeed += (pull - head * 170 - headSpeed * 19) * (dt / steps)
			head += headSpeed * (dt / steps)
		end
		head = Vector3.new(
			math.clamp(head.X, -0.07, 0.07),
			math.clamp(head.Y, -0.05, 0.05),
			math.clamp(head.Z, -0.08, 0.08)
		)
		-- For those whom it makes ill: Reduce Motion in Roblox's own settings keeps the head still
		local still = GuiService.ReducedMotionEnabled
		if still then
			head, headSpeed = Vector3.zero, Vector3.zero
		end
		local layout = Rig.Layouts[car.kind]
		local eye = layout.eye
		if Driver.seat ~= 1 then
			local seat = layout.seats[Driver.seat]
			eye = Vector3.new(seat.X, seat.Y - 0.21, eye.Z)
		end
		-- Look a little into the bend, as drivers do
		local lead = if still
			then 0
			else -car.feed.steer * 0.28 * math.clamp(math.abs(car.feed.speed) / 8, 0, 1)
		camera.CFrame = base
			* CFrame.new(Rig.point(eye) + head / Rig.STUD)
			* CFrame.Angles(0, View.yaw + lead, 0)
			* CFrame.Angles(View.pitch - head.Z * 0.25, 0, -head.X * 0.5)
		camera.FieldOfView = 68
	else
		hideHead(false)
		idle += dt
		if idle > 2.5 and math.abs(car.feed.speed) > 3 then
			orbit = orbit:Lerp(Vector2.new(0, -0.16), 1 - math.exp(-2 * dt))
		end
		local _, turn = base:ToOrientation()
		local level = CFrame.new(base.Position) * CFrame.Angles(0, turn, 0)
		chase = CFrame.new(level.Position)
			* chase.Rotation:Lerp(level.Rotation, 1 - math.exp(-5 * dt))
		local speed = math.abs(car.feed.speed)
		local far = 21 + math.min(speed * 0.09, 4)
		local aim = chase
			* CFrame.new(0, 4.4, 0)
			* CFrame.Angles(0, orbit.X, 0)
			* CFrame.Angles(orbit.Y, 0, 0)
		local want = aim * CFrame.new(0, 0, far)
		local params = RaycastParams.new()
		params.FilterDescendantsInstances = { car.model, Players.LocalPlayer.Character :: Model }
		local hit = workspace:Raycast(aim.Position, want.Position - aim.Position, params)
		if hit then
			want = aim * CFrame.new(0, 0, math.max(4, hit.Distance - 0.6))
		end
		camera.CFrame = want
		camera.FieldOfView = 62 + math.min(speed * 0.2, 9)
	end
end

-- Turn the head, or swing the outside camera, by an angle in radians
function View.turn(d: Vector2)
	if not Driver.ride or View.busy then
		return
	end
	if View.inside then
		View.yaw = math.clamp(View.yaw - d.X, -2.5, 2.5)
		View.pitch = math.clamp(View.pitch - d.Y, -1.15, 0.9)
	elseif d.Magnitude > 0 then
		idle = 0
		orbit = Vector2.new(orbit.X - d.X, math.clamp(orbit.Y - d.Y, -1.2, 0.1))
	end
end

local stick = Vector2.zero
local function lookStick(dt: number)
	if stick.Magnitude > 0.14 then
		View.turn(stick * stick.Magnitude * 2.6 * dt)
	end
end

function View.start()
	task.spawn(Arms.start)
	UserInputService.InputChanged:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Thumbstick2 then
			stick = Vector2.new(input.Position.X, -input.Position.Y)
			return
		end
		if input.UserInputType == Enum.UserInputType.MouseMovement then
			View.turn(
				Vector2.new(input.Delta.X, input.Delta.Y)
					* 0.0032
					* UserInputService.MouseDeltaSensitivity
			)
		end
	end)
	UserInputService.InputBegan:Connect(function(input)
		if
			Driver.ride
			and (input.KeyCode == Enum.KeyCode.V or input.KeyCode == Enum.KeyCode.ButtonX)
		then
			View.inside = not View.inside
		end
	end)
	RunService:BindToRenderStep("Car", Enum.RenderPriority.Camera.Value + 1, function(dt)
		Visuals.step(dt)
		Hands.step(dt)
		lookStick(dt)
		View.step(dt)
		Arms.step(Driver.ride, View.inside and View.free == nil and Driver.seat == 1)
	end)
end

return View
