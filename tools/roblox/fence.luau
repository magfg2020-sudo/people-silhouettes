local EVERY, HEIGHT = 7, 3.5 -- studs between posts, height of the fence
local COLOR, MATERIAL = Color3.fromRGB(116, 82, 54), Enum.Material.Wood

local marks = game:GetService("Selection"):Get() -- the marker parts, in the order you clicked them
assert(#marks >= 2, "Select two or more marker parts, in order")
local params = RaycastParams.new()
params.FilterDescendantsInstances = marks -- the ray must not hit the markers
local fence = Instance.new("Model")
fence.Name = "Fence"

local function add(name, size, cf)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.Size, p.CFrame, p.Color, p.Material = name, true, size, cf, COLOR, MATERIAL
	p.TopSurface, p.Parent = Enum.SurfaceType.Smooth, fence
end

local before
for i = 1, #marks - 1 do
	local a, b = marks[i].Position, marks[i + 1].Position
	local flat = Vector3.new(b.X - a.X, 0, b.Z - a.Z)
	local count = math.max(1, math.ceil(flat.Magnitude / EVERY))
	for k = if i == 1 then 0 else 1, count do
		local p = a:Lerp(b, k / count)
		local hit = workspace:Raycast(Vector3.new(p.X, p.Y + 200, p.Z), Vector3.new(0, -1000, 0), params)
		if hit then
			local foot = hit.Position
			add("Post", Vector3.new(0.6, HEIGHT + 1, 0.6), CFrame.lookAt(foot, foot + flat) * CFrame.new(0, HEIGHT / 2 - 0.5, 0))
			if before then
				for _, h in { 0.3, 0.6, 0.9 } do
					local up = Vector3.new(0, HEIGHT * h, 0)
					local from, to = before + up, foot + up
					add("Rail", Vector3.new(0.25, 0.45, (to - from).Magnitude), CFrame.lookAt((from + to) / 2, to))
				end
			end
			before = foot
		else
			before = nil -- no ground here: leave a gap
		end
	end
end
fence.Parent = workspace
