--!strict
-- The mileage counter: number wheels that turn as you drive, laid over the painted digits under the speedometer.
local Drive = game:GetService("ReplicatedStorage").Shared.Drive
local Counter = require(Drive.Counter)
local Rig = require(Drive.Rig)

local Odometer = {}
-- Metres on the dial's face from the needle's pivot. tenth: the last wheel counts tenths of a mile, black on white
type Row = {
	down: number,
	wide: number,
	high: number,
	wheels: number,
	tenth: boolean,
	trip: boolean?,
	back: number, -- how far behind the needle's pivot
}
local ROWS: { [string]: { Row } } = {
	Sedan = {
		{ down = 0.032, wide = 0.040, high = 0.011, wheels = 6, tenth = false, back = 0.0022 },
	},
	Hatchback = {
		{ down = 0.0285, wide = 0.034, high = 0.009, wheels = 6, tenth = false, back = 0.0019 },
	},
	Pickup = {
		{ down = 0.0265, wide = 0.046, high = 0.0115, wheels = 6, tenth = true, back = 0.0024 },
		{
			down = 0.0410,
			wide = 0.032,
			high = 0.0085,
			wheels = 4,
			tenth = true,
			trip = true,
			back = 0.0024,
		},
	},
	Van = {
		{ down = 0.0300, wide = 0.052, high = 0.0125, wheels = 7, tenth = true, back = 0.0024 },
	},
}
local WHITE, BLACK = Color3.fromRGB(226, 226, 218), Color3.fromRGB(14, 14, 15)
local MILE = 1609.344

type Wheel = { roll: Frame, one: TextLabel, two: TextLabel, at: number }
export type Counter = {
	rows: { { wheels: { Wheel }, tenth: boolean, trip: boolean, gui: SurfaceGui } },
	run: number, -- metres since the server last told us the total
	trip: number,
	km: number,
	lit: boolean?,
}

local function digit(parent: Instance, y: number, ink: Color3): TextLabel
	local l = Instance.new("TextLabel")
	l.Size, l.Position, l.BackgroundTransparency = UDim2.fromScale(1, 1), UDim2.fromScale(0, y), 1
	l.TextColor3, l.TextScaled = ink, true
	l.FontFace = Font.fromEnum(Enum.Font.GothamMedium)
	l.Parent = parent
	return l
end

function Odometer.new(
	kind: string,
	pivot: Vector3,
	axis: Vector3,
	root: BasePart,
	origin: CFrame,
	parent: Instance
): Counter?
	local rows = ROWS[kind]
	if not rows then
		return nil
	end
	local counter: Counter = { rows = {}, run = 0, trip = 0, km = 0 }
	-- The axis points into the dial; the face looks at the driver
	local out = -axis.Unit
	local right = (Vector3.xAxis - out * out.X).Unit
	local face = CFrame.fromMatrix(pivot, right, out:Cross(right), out)
	for _, r in rows do
		local part = Instance.new("Part")
		part.Name, part.Material = "Odometer", Enum.Material.SmoothPlastic
		part.Color, part.CastShadow, part.Massless = BLACK, false, true
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.Size = Vector3.new(r.wide, r.high, 0.0006) / Rig.STUD
		local rest = face * CFrame.new(Vector3.new(0, -r.down, -r.back) / Rig.STUD)
		part.CFrame = root.CFrame * origin * rest
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1, weld.C0 = root, part, origin * rest
		weld.Parent = part
		local gui = Instance.new("SurfaceGui")
		gui.Face, gui.SizingMode = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.FixedSize
		gui.CanvasSize = Vector2.new(math.round(r.wide * 6500), math.round(r.high * 6500))
		gui.LightInfluence = 1
		gui.Parent = part
		local wheels = {}
		for i = 1, r.wheels do
			local pale = r.tenth and i == r.wheels
			local window = Instance.new("Frame")
			window.Size = UDim2.new(0.94 / r.wheels, -2, 0.86, 0)
			window.Position = UDim2.new(0.03 + (i - 1) * 0.94 / r.wheels, 1, 0.07, 0)
			window.BackgroundColor3, window.BorderSizePixel = if pale then WHITE else BLACK, 0
			window.ClipsDescendants = true
			window.Parent = gui
			local roll = Instance.new("Frame")
			roll.Size, roll.BackgroundTransparency = UDim2.fromScale(1, 1), 1
			roll.Parent = window
			local ink = if pale then BLACK else WHITE
			wheels[i] =
				{ roll = roll, one = digit(roll, 0, ink), two = digit(roll, 1, ink), at = -1 }
		end
		part.Parent = parent
		table.insert(
			counter.rows,
			{ wheels = wheels, tenth = r.tenth, trip = r.trip == true, gui = gui }
		)
	end
	return counter
end

-- moved: metres since the last frame. km: the total the server knows
function Odometer.step(c: Counter, km: number, moved: number, lit: boolean)
	if km ~= c.km then
		-- Never backwards, however the two counts differ
		c.run = math.clamp(c.km * 1000 + c.run - km * 1000, 0, 400)
		c.km = km
	end
	c.run += moved
	c.trip += moved
	for _, row in c.rows do
		local miles = (if row.trip then c.trip else km * 1000 + c.run) / MILE
		for i, place in Counter.wheels(if row.tenth then miles * 10 else miles, #row.wheels) do
			local w = row.wheels[i]
			if math.abs(place - w.at) > 0.02 then
				local d = place // 1
				if d ~= w.at // 1 or w.at < 0 then
					w.one.Text, w.two.Text = tostring(d % 10), tostring((d + 1) % 10)
				end
				w.at = place
				w.roll.Position = UDim2.fromScale(0, -(place % 1))
			end
		end
		if c.lit ~= lit then
			row.gui.LightInfluence, row.gui.Brightness =
				if lit then 0 else 1, if lit then 0.55 else 1
		end
	end
	c.lit = lit
end

return Odometer
