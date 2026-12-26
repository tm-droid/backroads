--!strict
-- At speed the eye is on the road far ahead and the cabin goes soft; a look down at the dials brings it back.
local Lighting = game:GetService("Lighting")
local Driver = require(script.Parent.Driver)
local View = require(script.Parent.View)

local Focus = {}
local effect: DepthOfFieldEffect?
local soft = 0

function Focus.step(dt: number)
	local lens = effect
	if not lens then
		lens = Instance.new("DepthOfFieldEffect")
		lens.Name, lens.FarIntensity, lens.Enabled = "Focus", 0, false
		-- Sharp from just past the dashboard to the horizon
		lens.FocusDistance, lens.InFocusRadius = 250, 245
		lens.Parent = Lighting
		effect = lens
	end
	local car = Driver.ride
	local goal = 0
	if car and car.ready and View.inside and not View.free and not View.busy then
		local mph = math.abs(car.feed.speed) * 2.237
		local down = workspace.CurrentCamera.CFrame:ToObjectSpace(car.root.CFrame).LookVector.Y
		goal = 0.22 * math.clamp((mph - 35) / 35, 0, 1) * math.clamp(1 - down / 0.2, 0, 1)
	end
	soft += (goal - soft) * (1 - math.exp(-3 * dt))
	lens.NearIntensity, lens.Enabled = soft, soft > 0.01
end

return Focus
