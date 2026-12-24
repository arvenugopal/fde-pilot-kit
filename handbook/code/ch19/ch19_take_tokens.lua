-- [region lua]
-- KEYS: one hash per limit, for example the user key and the global key
-- ARGV: cost, then for each key: capacity, refill, period in seconds
-- Returns 0 if allowed, else the microseconds to wait.
local time = redis.call('TIME')
local now = time[1] * 1000000 + time[2]
local cost, wait, new = tonumber(ARGV[1]), 0, {}

for i, key in ipairs(KEYS) do
  local capacity = tonumber(ARGV[3 * i - 1])
  local refill = tonumber(ARGV[3 * i])
  local token = tonumber(ARGV[3 * i + 1]) * 1000000
  if cost < 1 or cost > capacity or refill < 1 or token < 1 then
    return redis.error_reply('ERR bad cost or limit')
  end
  local full = capacity * token
  local old = redis.call('HMGET', key, 'units', 'last')
  local units = tonumber(old[1]) or full
  local last = tonumber(old[2]) or now
  if now > last then
    units = math.min(full, units + (now - last) * refill)
    last = now
  end
  local missing = cost * token - units
  if missing > 0 then
    wait = math.max(wait, math.ceil(missing / refill))
  end
  units = units - cost * token
  local ms_to_full = math.ceil((full - units) / refill / 1000)
  new[i] = {units, last, ms_to_full}
end

if wait == 0 then
  for i, key in ipairs(KEYS) do
    redis.call('HSET', key, 'units', new[i][1], 'last', new[i][2])
    redis.call('PEXPIRE', key, new[i][3] + 1000)
  end
end
return wait
-- [end lua]
