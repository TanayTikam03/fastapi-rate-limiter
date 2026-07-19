from fastapi import FastAPI, Request, HTTPException
import redis

app = FastAPI(title="My Rate Limiter API")

# 1. Open the connection to the Redis database container
db = redis.Redis(host='redis', port=6379, decode_responses=True)

@app.get("/")
def root(request: Request):
    # 2. Get the specific IP address of the user knocking on the door
    user_ip = request.client.host
    
    # 3. Ask Redis: "Does this IP have a bucket of tokens?"
    current_tokens = db.get(user_ip)
    
    # 4. If they have never visited before, create a new bucket for them
    if current_tokens is None:
        db.set(user_ip, 5)          # Give them 5 tokens
        db.expire(user_ip, 10)      # Delete their bucket after 10 seconds (This is how it resets!)
        # Subtract 1 for their first visit
        db.decr(user_ip)
        return {"message": "Welcome! You have 4 tokens left.", "ip": user_ip}
        
    # 5. If they DO have a bucket, check how many tokens are left
    current_tokens = int(current_tokens)
    
    if current_tokens <= 0:
        # The Bouncer: Kick them out with a 429 error!
        raise HTTPException(status_code=429, detail="Too Many Requests! You are blocked for a few seconds.")
        
    # 6. If they have tokens left, subtract 1 and let them in
    db.decr(user_ip)
    return {"message": f"Welcome back! You have {current_tokens - 1} tokens left.", "ip": user_ip}