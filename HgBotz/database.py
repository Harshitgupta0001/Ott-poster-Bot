
import motor.motor_asyncio
from config import HgBotz 

client = motor.motor_asyncio.AsyncIOMotorClient(HgBotz.DB_URL)
db = client[HgBotz.DB_NAME]
chnl_ids = db.chnl_ids
users = db.users
premium = db.premium

#insert user data
async def insert(user_id):
    user_det = {"_id": user_id, "msg_count": 0}
    try:
        await users.insert_one(user_det)
    except:
        pass
        
# Total User
async def total_user():
    user = await users.count_documents({})
    return user

async def getid():
    all_users = users.find({})
    return all_users

async def delete(id):
    await users.delete_one(id)
                     


# Increase message count by 1, return updated count
async def increase_msg_count(user_id: int) -> int:
    await insert(user_id)
    user = await users.find_one({"_id": user_id})
    new_count = user.get("msg_count", 0) + 1
    await users.update_one({"_id": user_id}, {"$set": {"msg_count": new_count}})
    return new_count


# Check if user is premium
async def is_premium(user_id: int) -> bool:
    prem = await premium.find_one({"_id": user_id})
    return prem is not None


# Set user as premium and reset msg_count to 0
async def set_premium(user_id: int):
    await premium.update_one({"_id": user_id}, {"$set": {"premium": True}}, upsert=True)
    await users.update_one({"_id": user_id}, {"$set": {"msg_count": 0}}, upsert=True)
