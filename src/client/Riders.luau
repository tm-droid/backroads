--!strict
-- The people a driver is hired for: waiting at the kerb, then sitting in the car. The server only says who and where
-- (server/Load.luau); every player's own screen draws them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Body = require(script.Parent.Body)
local Rig = require(Shared.Drive.Rig)
local Visuals = require(script.Parent.Visuals)

local Riders = {}
local STUD = 0.28
local SEEN = 900 -- studs, for someone waiting

type Shown = { body: Body.Body, who: string, lean: number, last: CFrame }
local shown: { [Instance]: Shown } = {}
local making: { [Instance]: boolean } = {}
local rad = math.rad

local function drop(owner: Instance)
	shown[owner].body.model:Destroy()
	shown[owner] = nil
end

-- The body for this car or this spot, made while the game goes on
local function bodyOf(owner: Instance, who: string, how: string): Shown?
	local s = shown[owner]
	if s and s.who ~= who then
		drop(owner)
		s = nil :: any
	end
	if not s and not making[owner] then
		making[owner] = true
		task.spawn(function()
			local body = Body.make(who, how)
			making[owner] = nil
			if body then
				shown[owner] = { body = body, who = who, lean = 0, last = CFrame.identity }
			end
		end)
	end
	return s
end

function Riders.step(dt: number)
	local now = workspace:GetServerTimeNow() % 86400
	local waiting = workspace:FindFirstChild("Waiting")
	for owner in shown do
		local car = owner:IsA("Model") and Visuals.cars[owner]
		local here = if car
			then type(owner:GetAttribute("Rider")) == "string"
			else waiting ~= nil and owner.Parent == waiting
		if not here then
			drop(owner)
		end
	end
	for owner, car in Visuals.cars do
		local who, seat = owner:GetAttribute("Rider"), owner:GetAttribute("RiderSeat")
		if type(who) ~= "string" or type(seat) ~= "number" or not car.ready then
			continue
		end
		local s = bodyOf(owner, who, "Sit")
		local spot = Rig.Layouts[car.kind].seats[seat]
		if not s or not spot then
			continue
		end
		-- The body goes with the bends a moment after the car does
		local spin = car.root.AssemblyAngularVelocity.Y
		local pull = math.clamp(spin * car.root.AssemblyLinearVelocity.Magnitude * STUD, -5, 5)
		s.lean += (pull - s.lean) * math.min(1, dt * 3)
		local base = car.root.CFrame * car.origin * CFrame.new(Rig.point(spot))
		local side, up = Body.glance(now, #who + seat)
		if side > 24 then
			side += 14 -- all the way round to the driver
		end
		Body.pose(s.body, base * CFrame.Angles(0, 0, rad(-s.lean * 0.5)), {
			Neck = CFrame.Angles(rad(up), rad(side), rad(s.lean * 1.4)),
		})
	end
	if not waiting then
		return
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	for _, place in waiting:GetChildren() do
		local at, who = place:GetAttribute("At"), place:GetAttribute("Who")
		if
			typeof(at) ~= "CFrame"
			or type(who) ~= "string"
			or (at.Position - eye).Magnitude > SEEN
		then
			if shown[place] then
				drop(place)
			end
			continue
		end
		local s = bodyOf(place, who, "Walk")
		if not s then
			continue
		end
		local sway = math.sin(now * 0.9 + #who)
		local look = at:PointToObjectSpace(eye)
		local far = look.Magnitude * STUD
		local side, up = Body.glance(now, #who)
		if far < 60 then -- they have seen the car
			side, up = math.clamp(math.deg(math.atan2(-look.X, -look.Z)), -62, 62), 0
		end
		local turns = {
			Neck = CFrame.Angles(rad(up), rad(side), 0),
			Waist = CFrame.Angles(rad(0.6 * sway), 0, rad(0.7 * sway)),
			LeftShoulder = CFrame.Angles(rad(2 + sway), 0, 0),
			LeftElbow = CFrame.Angles(rad(12), 0, 0),
			RightShoulder = CFrame.Angles(rad(2 - sway), 0, 0),
			RightElbow = CFrame.Angles(rad(12), 0, 0),
		}
		if place:GetAttribute("Hail") and far < 45 and far > 9 then -- a raised hand, so that the driver knows who it is
			turns.RightShoulder = CFrame.Angles(rad(128), 0, rad(8))
			turns.RightElbow = CFrame.Angles(rad(28), 0, rad(16 * math.sin(now * 7)))
		end
		Body.pose(s.body, at, turns)
	end
end

return Riders
