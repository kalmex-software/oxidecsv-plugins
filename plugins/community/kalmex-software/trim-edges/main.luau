function run(batch, params, ctx)
    local out = table.create(#batch)
    for i, value in ipairs(batch) do
        out[i] = value:match("^[ \t]*(.-)[ \t]*$")
    end
    return out
end
