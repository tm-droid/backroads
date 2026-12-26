--!strict
-- How the number wheels of a mileage counter stand.
local Counter = {}

-- Each wheel's place, first to last, for a count of the last one's unit. Only the last one creeps; each of the others is
-- pushed on while all the wheels after it go from nine to nought.
function Counter.wheels(count: number, many: number): { number }
	local places = table.create(many, 0)
	local whole, part = math.floor(count), count % 1
	places[many] = whole % 10 + part
	local push = if whole % 10 == 9 then math.max(0, part - 0.8) * 5 else 0
	for i = many - 1, 1, -1 do
		whole //= 10
		places[i] = whole % 10 + push
		push = if whole % 10 == 9 then push else 0
	end
	return places
end

return Counter
