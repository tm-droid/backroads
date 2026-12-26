--!strict
-- The driver's own arms, seen from the driver's eyes: hands closed on the wheel, elbows bent, jacket sleeves.
-- Only our own screen has them. Other people see the avatar's arms, which Hands moves.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Models = require(Shared.Models)
local Rig = require(Shared.Drive.Rig)
local Hands = require(script.Parent.Hands)
local Visuals = require(script.Parent.Visuals)

local Arms = {}
Arms.shown = false
type Piece = { part: BasePart, rest: CFrame }
local pieces: { [string]: { Piece } } = {}
local model: Model? = nil
local parts: { BasePart }, frames: { CFrame } = {}, {}
local AWAY = CFrame.new(0, -5000, 0)
local M = 1 / Rig.STUD
local UPPER, FORE = 0.30 * M, 0.262 * M -- elbow to shoulder, wrist to elbow
local WRIST = Vector3.new(-0.028, 0, 0.1035) * M -- from the middle of the grip, left hand
local TILT = math.rad(24) -- the rim crosses the palm on a slant, so the forearm can hang

function Arms.start()
	local source = Models.get("Arms")
	if not source then
		return
	end
	local copy = source:Clone()
	for _, p in copy:GetChildren() do
		if p:IsA("BasePart") then
			local move = p:GetAttribute("Move") :: string
			local pivot = p:GetAttribute("Pivot") :: Vector3
			pieces[move] = pieces[move] or {}
			table.insert(pieces[move], { part = p, rest = CFrame.new(-pivot) * p.CFrame })
			p.CanCollide, p.CanQuery, p.CanTouch, p.Anchored = false, false, false, true
			p.CastShadow = false
			p.CFrame = AWAY
		end
	end
	copy.Name = "Arms"
	copy.Parent = workspace.CurrentCamera
	model = copy
end

local function put(name: string, at: CFrame)
	for _, p in pieces[name] or {} do
		table.insert(parts, p.part)
		table.insert(frames, at * p.rest)
	end
end

-- Skin as the player's avatar has it
local function colour()
	local body = Players.LocalPlayer.Character
	local hand = body and (body:FindFirstChild("LeftHand") or body:FindFirstChild("Left Arm"))
	if hand and hand:IsA("BasePart") then
		-- Plain white, grey or blue avatars still get a person's hands
		local h, s, v = hand.Color:ToHSV()
		local real = s > 0.12 and v > 0.15 and (h < 0.12 or h > 0.95)
		local skin = if real then hand.Color else Color3.fromRGB(206, 160, 132)
		for _, name in { "Hand_L", "Hand_R" } do
			for _, p in pieces[name] or {} do
				p.part.Color = if p.part.Name == "Nail"
					then skin:Lerp(Color3.fromRGB(240, 200, 186), 0.35)
					else skin
			end
		end
	end
end

function Arms.step(ride: Visuals.Car?, show: boolean)
	if not model then
		return
	end
	local ready = show and ride ~= nil and ride.ready and Hands.hold.Left ~= nil
	if not ready then
		if Arms.shown then
			Arms.shown = false
			for _, list in pieces do
				for _, p in list do
					p.part.CFrame = AWAY
				end
			end
		end
		return
	end
	local car = ride :: Visuals.Car
	if not Arms.shown then
		Arms.shown = true
		colour()
	end
	table.clear(parts)
	table.clear(frames)
	local base = car.root.CFrame * car.origin
	local eye = Rig.point(Rig.Layouts[car.kind].eye)
	for name, side in { Left = -1, Right = 1 } do
		local tag = if side < 0 then "_L" else "_R"
		-- Leaning the hand back about the line across the rim drops the wrist
		local tilt = if side > 0 then TILT * (1 - 0.6 * Hands.away) else TILT
		local hand = Hands.hold[name] * CFrame.Angles(tilt, 0, 0)
		local wrist = hand * Vector3.new(WRIST.X * -side, WRIST.Y, WRIST.Z)
		local shoulder = eye + Vector3.new(side * 0.20, -0.23, 0.04) * M
		local reach = wrist - shoulder
		local most = (UPPER + FORE) * 0.985
		if reach.Magnitude > most then -- the shoulder comes forward
			shoulder = wrist - reach.Unit * most
			reach = wrist - shoulder
		end
		local long = reach.Magnitude
		local along = (UPPER * UPPER - FORE * FORE + long * long) / (2 * long)
		local high = math.sqrt(math.max(0, UPPER * UPPER - along * along))
		-- Elbows hang down and a little out
		local pole = Vector3.new(side * 0.45, -1, 0.1)
		pole = (pole - reach.Unit * pole:Dot(reach.Unit)).Unit
		local elbow = shoulder + reach.Unit * along + pole * high
		put("Hand" .. tag, base * hand)
		local function limb(from: Vector3, to: Vector3): CFrame
			local up = (to - from).Unit
			return CFrame.fromMatrix(from, up:Cross(hand.ZVector).Unit, up)
		end
		put("Fore" .. tag, base * limb(wrist, elbow))
		put("Upper" .. tag, base * limb(elbow, shoulder))
	end
	workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end

return Arms
