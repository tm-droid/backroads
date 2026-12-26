--!strict
-- One of the townspeople (models/people.py) or a deer (models/deer.py), put together from limbs that turn at the hips,
-- knees, shoulders and so on.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Models = require(ReplicatedStorage:WaitForChild("Shared").Models)

local Body = {}
type Limb = { pivot: CFrame, back: CFrame, parent: string? }
export type Body = {
	model: Model,
	parts: { BasePart },
	rest: { CFrame },
	limb: { string },
	limbs: { [string]: Limb },
	places: { CFrame },
	order: { string },
}
-- Each after the one it hangs from
local ORDER = {
	"Waist",
	"Neck",
	"LeftHip",
	"RightHip",
	"LeftKnee",
	"RightKnee",
	"LeftShoulder",
	"RightShoulder",
	"LeftElbow",
	"RightElbow",
}

-- how: "Walk", standing on the ground at zero, or "Sit", with the hips at zero
function Body.make(who: string, how: string): Body?
	return Body.load("Person" .. who .. how, ORDER)
end

-- Any model of limbs; order names them, each after the one it hangs from
function Body.load(name: string, order: { string }): Body?
	local source = Models.get(name)
	if not source then
		return nil
	end
	local model = Instance.new("Model")
	model.Name = name
	local body: Body = {
		model = model,
		parts = {},
		rest = {},
		limb = {},
		limbs = {},
		places = {},
		order = order,
	}
	for _, p in source:GetDescendants() do
		if p:IsA("BasePart") then
			local part = p:Clone()
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
			part.Parent = model
			local limb, pivot = p:GetAttribute("Move"), p:GetAttribute("Pivot")
			table.insert(body.parts, part)
			table.insert(body.rest, p.CFrame)
			table.insert(body.limb, limb)
			if pivot then
				local at = CFrame.new(pivot)
				body.limbs[limb] =
					{ pivot = at, back = at:Inverse(), parent = p:GetAttribute("Parent") }
			end
		end
	end
	model.Parent = workspace.CurrentCamera
	return body
end

-- Put the body somewhere, with its limbs turned
function Body.pose(body: Body, base: CFrame, turns: { [string]: CFrame })
	local at: { [string]: CFrame } = {}
	for _, name in body.order do
		local limb = body.limbs[name]
		if limb then
			local from = limb.parent and at[limb.parent] or base
			local turn = turns[name]
			at[name] = if turn then from * limb.pivot * turn * limb.back else from
		end
	end
	for i, rest in body.rest do
		body.places[i] = (at[body.limb[i]] or base) * rest
	end
	workspace:BulkMoveTo(body.parts, body.places, Enum.BulkMoveMode.FireCFrameChanged)
end

-- Where someone's eyes wander: left and right, up and down, in degrees. Still for a while, then a quick turn
function Body.glance(now: number, seed: number): (number, number)
	local function at(i: number): (number, number)
		local a = math.noise(i * 7.31, seed * 3.7) * 2
		return math.clamp(a, -1, 1) * 38,
			math.clamp(math.noise(i * 5.17, seed * 9.1) * 2, -1, 1) * 9
	end
	local beat = now / 3.4 + seed * 0.37
	local i = math.floor(beat)
	local k = math.clamp((beat - i) * 8, 0, 1)
	k = k * k * (3 - 2 * k)
	local a, b = at(i - 1)
	local c, d = at(i)
	return a + (c - a) * k, b + (d - b) * k
end

return Body
