--!strict
-- The player's hands and feet: reads keys, sticks and touch, and runs our car's physics.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Car = require(Shared.Drive.Car)
local Net = require(Shared.Net)
local Steering = require(Shared.Drive.Steering)
local Tyre = require(Shared.Drive.Tyre)
local Knock = require(script.Parent.Knock)
local Visuals = require(script.Parent.Visuals)

local Driver = {}
Driver.car = nil :: Visuals.Car? -- the one we drive
Driver.ride = nil :: Visuals.Car? -- the one we sit in, driving or not
Driver.seat = 0
Driver.relaxed = true
Driver.manual = false
Driver.touch = { throttle = 0, brake = 0, steer = 0, handbrake = false }
local dug, lent = 0, false -- seconds spent spinning on the spot; four-wheel drive put in by the driving help
Driver.override = nil :: { throttle: number?, brake: number?, steer: number?, handbrake: number? }? -- for tests
Driver.horn = false
Driver.busy = false -- the map or the work board is open
Driver.choosing = false -- the stick moves along the buttons of the work board
Driver.parked = false -- the parking brake was left on by hand
Driver.cranking = false -- the key is held at start

local foot = { throttle = 0, brake = 0 }
local steer = 0
local held: { [Enum.KeyCode]: boolean } = {}
local stick = { steer = 0, throttle = 0, brake = 0 }
local lastPad = false
local sent = 0
local starting = 0

local function down(...: Enum.KeyCode): boolean
	for _, key in { ... } do
		if held[key] then
			return true
		end
	end
	return false
end

local function use(action: { [string]: any })
	Net.Cabin:FireServer(action)
end
Driver.use = use

local function shiftBy(by: number)
	local car = Driver.car
	if car then
		local state = car.chassis.state
		Car.shift(car.chassis.spec, state, state.wanted + by)
	end
end

function Driver.press(code: Enum.KeyCode)
	local ride = Driver.ride
	if not ride then
		return
	end
	local s = ride.cabin
	-- On a gamepad B is the clutch too, so with manual gears it only opens the door once the engine is off
	local out = code == Enum.KeyCode.ButtonB
		and math.abs(ride.feed.speed) < 1
		and (Driver.seat ~= 1 or not Driver.manual or not ride.feed.running)
	if code == Enum.KeyCode.F or out then
		Net.Car:FireServer("leave")
	elseif code == Enum.KeyCode.R then
		use({ kind = "radio", value = (s.radio + 1) % 5 })
	end
	if not Driver.car then
		return
	end
	if code == Enum.KeyCode.I or code == Enum.KeyCode.ButtonY then
		if s.key == 2 and ride.chassis.state.running then
			use({ kind = "key", value = 0 })
		else
			use({ kind = "key", value = 2 })
			starting = 2.2
		end
	elseif code == Enum.KeyCode.Q or code == Enum.KeyCode.ButtonL1 then
		shiftBy(-1)
	elseif code == Enum.KeyCode.E or code == Enum.KeyCode.ButtonR1 then
		shiftBy(1)
	elseif code == Enum.KeyCode.Z or code == Enum.KeyCode.DPadLeft then
		use({ kind = "indicator", value = -1 })
	elseif code == Enum.KeyCode.C or code == Enum.KeyCode.DPadRight then
		use({ kind = "indicator", value = 1 })
	elseif code == Enum.KeyCode.X then
		use({ kind = "hazard" })
	elseif code == Enum.KeyCode.L then
		use({ kind = "lights", value = (s.lights + 1) % 3 })
	elseif code == Enum.KeyCode.K then
		use({ kind = "high" })
	elseif code == Enum.KeyCode.J or code == Enum.KeyCode.DPadDown then
		use({ kind = "wipers", value = (s.wipers + 1) % 4 })
	elseif code == Enum.KeyCode.Y then
		local state = ride.chassis.state
		if ride.chassis.spec.canFourWheel then
			state.fourWheel, dug, lent = not state.fourWheel, 0, false
		end
	elseif code == Enum.KeyCode.M then
		Driver.manual = not Driver.manual
	elseif code == Enum.KeyCode.N then
		Driver.relaxed = not Driver.relaxed
		Net.Jobs:FireServer("relaxed", Driver.relaxed)
	elseif code == Enum.KeyCode.Backspace then
		Net.Car:FireServer("upright")
	end
end

local function toward(now: number, goal: number, most: number): number
	return now + math.clamp(goal - now, -most, most)
end

local function drive(car: Visuals.Car, dt: number)
	local chassis = car.chassis
	local state, controls, speed = chassis.state, chassis.controls, chassis.speed
	local o = Driver.override
	-- What the player asks for
	local wantGas = math.max(
		if down(Enum.KeyCode.W, Enum.KeyCode.Up) then 1 else 0,
		stick.throttle,
		Driver.touch.throttle
	)
	local wantBrake = math.max(
		if down(Enum.KeyCode.S, Enum.KeyCode.Down) then 1 else 0,
		stick.brake,
		Driver.touch.brake
	)
	local wantSteer = (if down(Enum.KeyCode.D, Enum.KeyCode.Right) then 1 else 0)
		- (if down(Enum.KeyCode.A, Enum.KeyCode.Left) then 1 else 0)
	local precise = false
	if wantSteer == 0 then
		local s = if math.abs(stick.steer) > 0.02 and not Driver.choosing
			then stick.steer
			else Driver.touch.steer
		wantSteer, precise = s, math.abs(s) > 0 or lastPad
	end
	local hand = if down(Enum.KeyCode.Space, Enum.KeyCode.ButtonA)
			or Driver.touch.handbrake
			or Driver.parked
		then 1
		else 0
	if o then
		wantGas, wantBrake, wantSteer, hand =
			o.throttle or 0, o.brake or 0, o.steer or 0, o.handbrake or 0
	end

	-- In automatic, the brake pedal also asks for reverse once stopped, as players expect
	if not Driver.manual and state.running then
		local idle = state.gear == 0 and state.wanted == 0
		if wantGas > 0 and (idle or (state.wanted == -1 and speed > -0.6)) then
			Car.shift(chassis.spec, state, 1)
		elseif
			state.wanted >= 0
			and wantBrake > 0
			and math.abs(speed) < 0.4
			and foot.brake > 0.5
		then
			Car.shift(chassis.spec, state, -1)
		end
		if state.wanted == -1 and state.gear == -1 then
			wantGas, wantBrake = wantBrake, wantGas
		end
	end

	-- A foot takes a moment: quick to two thirds, slower to the floor
	local analogue = stick.throttle > 0 or stick.brake > 0
	foot.throttle = if analogue
		then stick.throttle
		else toward(
			foot.throttle,
			wantGas,
			dt * (if wantGas < foot.throttle then 6 elseif foot.throttle < 0.62 then 3 else 0.7)
		)
	if analogue and state.gear == -1 then
		foot.throttle = wantGas
	end
	foot.brake = toward(
		foot.brake,
		wantBrake,
		dt * (if wantBrake < foot.brake then 7 elseif foot.brake < 0.55 then 3.2 else 1.6)
	)

	local grip = Tyre.ground(chassis.surface[1], chassis.weather) * chassis.spec.grip
	local slide = if math.abs(speed) > 3 then math.atan2(chassis.sideways, math.abs(speed)) else 0
	steer = Steering.step(
		chassis.spec,
		steer,
		wantSteer,
		speed,
		slide,
		grip,
		precise,
		Driver.relaxed,
		dt
	)

	starting = math.max(0, starting - dt)
	controls.ignition = car.cabin.key == 2
	Driver.cranking = starting > 0 and not state.running and controls.ignition
	controls.starter = starting > 0 and not state.running and car.model:GetAttribute("Flat") ~= true
	controls.throttle, controls.brake, controls.steer = foot.throttle, foot.brake, steer
	-- A key can't rest on the brake as a foot does, so the driving help holds a stopped car until a pedal is pressed
	if
		Driver.relaxed
		and not Driver.manual
		and state.running
		and wantGas <= 0
		and math.abs(speed) < 0.7
	then
		controls.brake = math.max(controls.brake, 0.4)
	end
	controls.handbrake = toward(controls.handbrake, hand, dt * 6)
	-- Hold a parked car by itself when nothing is running
	if not state.running and math.abs(speed) < 0.5 then
		controls.handbrake = 1
	end
	controls.clutch = if Driver.manual and down(Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonB)
		then 1
		else 0
	local assists = chassis.assists
	assists.autoGears, assists.autoClutch = not Driver.manual, Driver.relaxed or not Driver.manual
	assists.abs, assists.traction = Driver.relaxed, Driver.relaxed

	chassis.weather.wet = workspace:GetAttribute("Wet") or 0
	chassis.weather.snow = workspace:GetAttribute("Snow") or 0
	local c = chassis.condition
	c.engine = car.model:GetAttribute("Engine") or 1
	c.brakes = car.model:GetAttribute("Brakes") or 1
	c.tyres = car.model:GetAttribute("Tyres") or 1
	c.springs = car.model:GetAttribute("Springs") or 1
	c.drift = if Driver.relaxed then 0.5 else 1
	local cargo = chassis.cargo
	cargo.on, cargo.trail =
		car.model:GetAttribute("Cargo") or 0, car.model:GetAttribute("Trail") or 0
	cargo.at = car.model:GetAttribute("CargoAt") or Vector3.zero
	chassis.weather.winter = car.model:GetAttribute("Winter") == true
	-- The server fills the tank; we only burn it
	local filled = car.model:GetAttribute("Filled") or 0
	if filled ~= car.filled then
		car.filled, state.fuel = filled, car.model:GetAttribute("Fuel") or state.fuel
	end
	-- Spinning on the spot with the driving help on: it puts a pickup into four-wheel drive, and out again on the move
	if chassis.spec.canFourWheel and Driver.relaxed then
		local slip = 0
		for _, w in state.wheels do
			slip = math.max(slip, w.slip)
		end
		dug = if not state.fourWheel
				and slip > 1.3
				and math.abs(speed) < 2
				and controls.throttle > 0.2
			then dug + dt
			else 0
		if dug > 0.8 then
			state.fourWheel, lent = true, true
		elseif lent and math.abs(speed) > 11 then
			state.fourWheel, lent = false, false
		end
	end
	chassis:step(dt)
	Knock.step(car.kind, car.root, chassis.origin)

	local f = car.feed
	f.steer, f.rpm, f.speed, f.throttle, f.brake =
		steer, Car.rpm(state), speed, foot.throttle, foot.brake
	f.gear, f.handbrake, f.fuel, f.heat, f.running =
		state.gear, controls.handbrake, state.fuel, state.heat, state.running
	f.clutch = if state.shifting > 0 then 1 else controls.clutch
	for i = 1, 4 do
		f.drop[i] += (chassis.drop[i] - f.drop[i]) * (1 - math.exp(-35 * dt))
		f.spin[i] = state.wheels[i].turned
	end
	sent += dt
	if sent > 1 / 15 then
		sent = 0
		Net.Telemetry:FireServer(steer, f.rpm, f.throttle, f.brake, f.gear, f.handbrake, state.fuel)
	end
end

local function seated(seat: Seat?)
	if Driver.car then
		Driver.car.live = false
	end
	Driver.car, Driver.ride, Driver.seat, Driver.parked = nil, nil, 0, false
	local model = seat and seat.Parent
	local index = seat and tonumber(string.match(seat.Name, "^Seat(%d)$"))
	if not model or not index then
		return
	end
	local car = Visuals.cars[model :: Model]
	if car then
		Driver.ride, Driver.seat = car, index
		dug, lent = 0, false
		if index == 1 then
			Driver.car, car.live = car, true
			car.chassis.params.FilterDescendantsInstances =
				{ car.model, Players.LocalPlayer.Character :: Model }
			car.chassis.state.fuel = car.model:GetAttribute("Fuel") or car.chassis.state.fuel
			steer, foot.throttle, foot.brake = 0, 0, 0
		end
	end
end

local function character(model: Model)
	local human = model:WaitForChild("Humanoid") :: Humanoid
	human:SetStateEnabled(Enum.HumanoidStateType.FallingDown, false)
	human:GetPropertyChangedSignal("SeatPart"):Connect(function()
		-- The handbrake keys also mean "jump", which would throw the driver out
		human:SetStateEnabled(Enum.HumanoidStateType.Jumping, human.SeatPart == nil)
		seated(human.SeatPart :: Seat?)
	end)
	human:SetStateEnabled(Enum.HumanoidStateType.Jumping, human.SeatPart == nil)
	seated(human.SeatPart :: Seat?)
end

function Driver.start()
	UserInputService.InputBegan:Connect(function(input, taken)
		if
			input.UserInputType == Enum.UserInputType.Keyboard
			or input.UserInputType == Enum.UserInputType.Gamepad1
		then
			lastPad = input.UserInputType == Enum.UserInputType.Gamepad1
			if lastPad and Driver.busy then
				return -- the buttons work the map or the board now
			end
			if not taken or Driver.ride then
				held[input.KeyCode] = true
				if not UserInputService:GetFocusedTextBox() then
					Driver.press(input.KeyCode)
				end
			end
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		held[input.KeyCode] = nil
	end)
	UserInputService.WindowFocusReleased:Connect(function()
		table.clear(held)
	end)
	UserInputService.InputChanged:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Thumbstick1 then
			local x = input.Position.X
			local past = math.max(0, math.abs(x) - 0.12) / 0.88
			stick.steer = math.sign(x) * past ^ 1.6
		elseif input.KeyCode == Enum.KeyCode.ButtonR2 then
			stick.throttle = input.Position.Z
		elseif input.KeyCode == Enum.KeyCode.ButtonL2 then
			stick.brake = input.Position.Z
		end
	end)
	RunService.PreSimulation:Connect(function(dt)
		Driver.horn = down(Enum.KeyCode.H, Enum.KeyCode.ButtonL3)
		local car = Driver.car
		if car and not car.root.Anchored then
			drive(car, math.min(dt, 1 / 20))
		end
	end)
	local player = Players.LocalPlayer
	player.CharacterAdded:Connect(character)
	if player.Character then
		character(player.Character)
	end
end

return Driver
