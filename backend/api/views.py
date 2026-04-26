from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from pymongo import MongoClient
from bson import ObjectId
import jwt
import hashlib
from datetime import datetime, timedelta
from django.conf import settings
from .serializers import UserSignupSerializer, UserLoginSerializer, ResourceSerializer, TransactionSerializer, RatingSerializer

client = MongoClient("mongodb://localhost:27017/")
db = client["agriexchange"]
users_collection = db["users"]
resources_collection = db["resources"]
transactions_collection = db["transactions"]
ratings_collection = db["ratings"]

SECRET_KEY = getattr(settings, 'SECRET_KEY_JWT', 'agriexchange_secret_key_2024')
ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24

def create_token(user_id, email):
    payload = {
        "user_id": str(user_id),
        "email": email,
        "exp": datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(request):
    auth = request.headers.get('Authorization')
    if not auth:
        return None
    try:
        token = auth.split(' ')[1]
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user = users_collection.find_one({"_id": ObjectId(payload["user_id"])})
        return user
    except:
        return None

@api_view(['POST'])
def signup(request):
    serializer = UserSignupSerializer(data=request.data)
    if serializer.is_valid():
        existing = users_collection.find_one({"email": serializer.validated_data['email']})
        if existing:
            return Response({"detail": "Email already registered."}, status=status.HTTP_400_BAD_REQUEST)
        user_doc = {
            "name": serializer.validated_data['name'],
            "email": serializer.validated_data['email'],
            "password": hashlib.sha256(serializer.validated_data['password'].encode()).hexdigest(),
            "role": serializer.validated_data['role'],
            "location": serializer.validated_data.get('location', ''),
            "phone": serializer.validated_data.get('phone', ''),
            "rating": 0.0,
            "rating_count": 0,
            "created_at": datetime.utcnow()
        }
        result = users_collection.insert_one(user_doc)
        return Response({"message": "Account created successfully! Please login."}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def login(request):
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = users_collection.find_one({
            "email": serializer.validated_data['email'],
            "password": hashlib.sha256(serializer.validated_data['password'].encode()).hexdigest()
        })
        if user:
            token = create_token(str(user["_id"]), user["email"])
            return Response({
                "access_token": token,
                "token_type": "bearer",
                "user": {
                    "id": str(user["_id"]),
                    "name": user["name"],
                    "email": user["email"],
                    "role": user["role"],
                    "location": user["location"]
                }
            })
    return Response({"detail": "Invalid email or password."}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['GET'])
def get_profile(request):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    user["id"] = str(user["_id"])
    user.pop("_id")
    user.pop("password", None)
    return Response(user)

@api_view(['GET'])
def get_user_profile(request, user_id):
    user = users_collection.find_one({"_id": ObjectId(user_id)})
    if not user:
        return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
    return Response({
        "id": str(user["_id"]),
        "name": user["name"],
        "role": user["role"],
        "location": user["location"],
        "rating": user["rating"],
        "rating_count": user["rating_count"]
    })

@api_view(['GET', 'POST'])
def resources_view(request):
    """Handle both GET (list resources) and POST (create resource)"""
    if request.method == 'POST':
        # Create resource
        user = get_current_user(request)
        if not user:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = ResourceSerializer(data=request.data)
        if serializer.is_valid():
            resource_doc = {
                "user_id": user["_id"],
                "name": serializer.validated_data['name'],
                "resource_type": serializer.validated_data['resource_type'],
                "quantity": serializer.validated_data['quantity'],
                "unit": serializer.validated_data['unit'],
                "location": serializer.validated_data['location'],
                "price": serializer.validated_data['price'],
                "description": serializer.validated_data.get('description', ''),
                "available": True,
                "created_at": datetime.utcnow()
            }
            resources_collection.insert_one(resource_doc)
            return Response({"message": "Resource posted successfully!"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    else:  # GET
        # List resources
        query = {"available": True}
        resource_type = request.query_params.get('resource_type')
        location = request.query_params.get('location')
        search = request.query_params.get('search')

        if resource_type:
            query["resource_type"] = resource_type
        if location:
            query["location"] = {"$regex": location, "$options": "i"}
        if search:
            query["$or"] = [
                {"name": {"$regex": search, "$options": "i"}},
                {"description": {"$regex": search, "$options": "i"}}
            ]

        resources = list(resources_collection.find(query).sort("created_at", -1))
        for r in resources:
            seller = users_collection.find_one({"_id": r["user_id"]})
            r["id"] = str(r["_id"])
            r["user_id"] = str(r["user_id"])
            r["seller_name"] = seller["name"] if seller else "Unknown"
            r["seller_role"] = seller["role"] if seller else "Unknown"
            r["seller_rating"] = seller["rating"] if seller else 0.0
            r.pop("_id")
        return Response(resources)

@api_view(['POST'])
def create_resource(request):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    serializer = ResourceSerializer(data=request.data)
    if serializer.is_valid():
        resource_doc = {
            "user_id": user["_id"],
            "name": serializer.validated_data['name'],
            "resource_type": serializer.validated_data['resource_type'],
            "quantity": serializer.validated_data['quantity'],
            "unit": serializer.validated_data['unit'],
            "location": serializer.validated_data['location'],
            "price": serializer.validated_data['price'],
            "description": serializer.validated_data.get('description', ''),
            "available": True,
            "created_at": datetime.utcnow()
        }
        resources_collection.insert_one(resource_doc)
        return Response({"message": "Resource posted successfully!"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def list_resources(request):
    query = {"available": True}
    resource_type = request.query_params.get('resource_type')
    location = request.query_params.get('location')
    search = request.query_params.get('search')

    if resource_type:
        query["resource_type"] = resource_type
    if location:
        query["location"] = {"$regex": location, "$options": "i"}
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]

    resources = list(resources_collection.find(query).sort("created_at", -1))
    for r in resources:
        seller = users_collection.find_one({"_id": r["user_id"]})
        r["id"] = str(r["_id"])
        r["user_id"] = str(r["user_id"])
        r["seller_name"] = seller["name"] if seller else "Unknown"
        r["seller_role"] = seller["role"] if seller else "Unknown"
        r["seller_rating"] = seller["rating"] if seller else 0.0
        r.pop("_id")
    return Response(resources)

@api_view(['GET'])
def my_resources(request):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    resources = list(resources_collection.find({"user_id": user["_id"]}).sort("created_at", -1))
    for r in resources:
        r["id"] = str(r["_id"])
        r["user_id"] = str(r["user_id"])
        r.pop("_id")
    return Response(resources)

@api_view(['DELETE'])
def delete_resource(request, resource_id):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    resource = resources_collection.find_one({"_id": ObjectId(resource_id), "user_id": user["_id"]})
    if not resource:
        return Response({"detail": "Resource not found or not yours."}, status=status.HTTP_404_NOT_FOUND)
    resources_collection.delete_one({"_id": ObjectId(resource_id)})
    return Response({"message": "Resource deleted."})

@api_view(['GET', 'POST'])
def transactions_view(request):
    """Handle both GET (list transactions) and POST (create transaction)"""
    if request.method == 'POST':
        # Create transaction
        user = get_current_user(request)
        if not user:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = TransactionSerializer(data=request.data)
        if serializer.is_valid():
            resource = resources_collection.find_one({"_id": ObjectId(serializer.validated_data['resource_id'])})
            seller = users_collection.find_one({"_id": ObjectId(serializer.validated_data['seller_id'])})
            if not resource or not seller:
                return Response({"detail": "Resource or seller not found."}, status=status.HTTP_404_NOT_FOUND)
            if str(resource["user_id"]) != serializer.validated_data['seller_id']:
                return Response({"detail": "Resource does not belong to seller."}, status=status.HTTP_400_BAD_REQUEST)
            if str(user["_id"]) == serializer.validated_data['seller_id']:
                return Response({"detail": "You cannot buy your own resource."}, status=status.HTTP_400_BAD_REQUEST)

            today = datetime.now().strftime("%d %B %Y")
            agreement = f"""
============================================================
         AGRIEXCHANGE TRADE AGREEMENT
              [AgriExchange Verified]
============================================================

Date: {today}

BUYER DETAILS:
  Name    : {user['name']}
  Email   : {user['email']}
  Location: {user.get('location', 'N/A')}

SELLER DETAILS:
  Name    : {seller['name']}
  Email   : {seller['email']}
  Location: {seller.get('location', 'N/A')}

RESOURCE DETAILS:
  Resource Name : {resource['name']}
  Resource Type : {resource['resource_type']}
  Quantity      : {serializer.validated_data['quantity']} {resource['unit']}
  Unit Price    : ₹{resource['price']}
  Total Amount  : ₹{serializer.validated_data['total_price']}

PAYMENT METHOD: {serializer.validated_data['payment_method']}

This agreement confirms that the above buyer and seller have
mutually agreed to exchange the mentioned resources under the
AgriExchange platform's terms and conditions.

              [AgriExchange Verified]
         Platform: agriexchange.in
============================================================
    """.strip()

            tx_doc = {
                "buyer_id": user["_id"],
                "seller_id": ObjectId(serializer.validated_data['seller_id']),
                "resource_id": ObjectId(serializer.validated_data['resource_id']),
                "quantity": serializer.validated_data['quantity'],
                "total_price": serializer.validated_data['total_price'],
                "status": "completed",
                "payment_method": serializer.validated_data['payment_method'],
                "agreement_text": agreement,
                "created_at": datetime.utcnow()
            }
            result = transactions_collection.insert_one(tx_doc)
            tx_id = str(result.inserted_id)

            resources_collection.update_one({"_id": ObjectId(serializer.validated_data['resource_id'])}, {"$set": {"available": False}})

            return Response({
                "message": "Transaction completed successfully!",
                "transaction_id": tx_id,
                "agreement": agreement
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    else:  # GET - redirect to my_transactions for logged-in user
        user = get_current_user(request)
        if not user:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
        
        txs = list(transactions_collection.find({
            "$or": [
                {"buyer_id": user["_id"]},
                {"seller_id": user["_id"]}
            ]
        }).sort("created_at", -1))

        for t in txs:
            buyer = users_collection.find_one({"_id": t["buyer_id"]})
            seller = users_collection.find_one({"_id": t["seller_id"]})
            resource = resources_collection.find_one({"_id": t["resource_id"]})
            t["id"] = str(t["_id"])
            t["buyer_id"] = str(t["buyer_id"])
            t["seller_id"] = str(t["seller_id"])
            t["resource_id"] = str(t["resource_id"])
            t["buyer_name"] = buyer["name"] if buyer else "Unknown"
            t["buyer_email"] = buyer["email"] if buyer else "Unknown"
            t["seller_name"] = seller["name"] if seller else "Unknown"
            t["seller_email"] = seller["email"] if seller else "Unknown"
            t["resource_name"] = resource["name"] if resource else "Unknown"
            t["resource_type"] = resource["resource_type"] if resource else "Unknown"
            t.pop("_id")
        return Response(txs)

@api_view(['POST'])
def create_transaction(request):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    serializer = TransactionSerializer(data=request.data)
    if serializer.is_valid():
        resource = resources_collection.find_one({"_id": ObjectId(serializer.validated_data['resource_id'])})
        seller = users_collection.find_one({"_id": ObjectId(serializer.validated_data['seller_id'])})
        if not resource or not seller:
            return Response({"detail": "Resource or seller not found."}, status=status.HTTP_404_NOT_FOUND)
        if str(resource["user_id"]) != serializer.validated_data['seller_id']:
            return Response({"detail": "Resource does not belong to seller."}, status=status.HTTP_400_BAD_REQUEST)
        if str(user["_id"]) == serializer.validated_data['seller_id']:
            return Response({"detail": "You cannot buy your own resource."}, status=status.HTTP_400_BAD_REQUEST)

        today = datetime.now().strftime("%d %B %Y")
        agreement = f"""
============================================================
         AGRIEXCHANGE TRADE AGREEMENT
              [AgriExchange Verified]
============================================================

Date: {today}

BUYER DETAILS:
  Name    : {user['name']}
  Email   : {user['email']}
  Location: {user.get('location', 'N/A')}

SELLER DETAILS:
  Name    : {seller['name']}
  Email   : {seller['email']}
  Location: {seller.get('location', 'N/A')}

RESOURCE DETAILS:
  Resource Name : {resource['name']}
  Resource Type : {resource['resource_type']}
  Quantity      : {serializer.validated_data['quantity']} {resource['unit']}
  Unit Price    : ₹{resource['price']}
  Total Amount  : ₹{serializer.validated_data['total_price']}

PAYMENT METHOD: {serializer.validated_data['payment_method']}

This agreement confirms that the above buyer and seller have
mutually agreed to exchange the mentioned resources under the
AgriExchange platform's terms and conditions.

              [AgriExchange Verified]
         Platform: agriexchange.in
============================================================
    """.strip()

        tx_doc = {
            "buyer_id": user["_id"],
            "seller_id": ObjectId(serializer.validated_data['seller_id']),
            "resource_id": ObjectId(serializer.validated_data['resource_id']),
            "quantity": serializer.validated_data['quantity'],
            "total_price": serializer.validated_data['total_price'],
            "status": "completed",
            "payment_method": serializer.validated_data['payment_method'],
            "agreement_text": agreement,
            "created_at": datetime.utcnow()
        }
        result = transactions_collection.insert_one(tx_doc)
        tx_id = str(result.inserted_id)

        resources_collection.update_one({"_id": ObjectId(serializer.validated_data['resource_id'])}, {"$set": {"available": False}})

        return Response({
            "message": "Transaction completed successfully!",
            "transaction_id": tx_id,
            "agreement": agreement
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def my_transactions(request):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    txs = list(transactions_collection.find({
        "$or": [
            {"buyer_id": user["_id"]},
            {"seller_id": user["_id"]}
        ]
    }).sort("created_at", -1))

    for t in txs:
        buyer = users_collection.find_one({"_id": t["buyer_id"]})
        seller = users_collection.find_one({"_id": t["seller_id"]})
        resource = resources_collection.find_one({"_id": t["resource_id"]})
        t["id"] = str(t["_id"])
        t["buyer_id"] = str(t["buyer_id"])
        t["seller_id"] = str(t["seller_id"])
        t["resource_id"] = str(t["resource_id"])
        t["buyer_name"] = buyer["name"] if buyer else "Unknown"
        t["buyer_email"] = buyer["email"] if buyer else "Unknown"
        t["seller_name"] = seller["name"] if seller else "Unknown"
        t["seller_email"] = seller["email"] if seller else "Unknown"
        t["resource_name"] = resource["name"] if resource else "Unknown"
        t["resource_type"] = resource["resource_type"] if resource else "Unknown"
        t.pop("_id")
    return Response(txs)

@api_view(['GET'])
def get_agreement(request, tx_id):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    tx = transactions_collection.find_one({
        "_id": ObjectId(tx_id),
        "$or": [
            {"buyer_id": user["_id"]},
            {"seller_id": user["_id"]}
        ]
    })
    if not tx:
        return Response({"detail": "Transaction not found."}, status=status.HTTP_404_NOT_FOUND)
    return Response({"agreement": tx["agreement_text"]})

@api_view(['POST'])
def submit_rating(request):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    serializer = RatingSerializer(data=request.data)
    if serializer.is_valid():
        existing = ratings_collection.find_one({
            "rater_id": user["_id"],
            "transaction_id": ObjectId(serializer.validated_data['transaction_id'])
        })
        if existing:
            return Response({"detail": "You already rated this transaction."}, status=status.HTTP_400_BAD_REQUEST)

        ratings_collection.insert_one({
            "rater_id": user["_id"],
            "rated_user_id": ObjectId(serializer.validated_data['rated_user_id']),
            "transaction_id": ObjectId(serializer.validated_data['transaction_id']),
            "rating": serializer.validated_data['rating'],
            "feedback": serializer.validated_data.get('feedback', ''),
            "created_at": datetime.utcnow()
        })

        pipeline = [
            {"$match": {"rated_user_id": ObjectId(serializer.validated_data['rated_user_id'])}},
            {"$group": {"_id": None, "avg": {"$avg": "$rating"}, "cnt": {"$sum": 1}}}
        ]
        result = list(ratings_collection.aggregate(pipeline))
        if result:
            avg = round(result[0]["avg"], 1)
            cnt = result[0]["cnt"]
        else:
            avg = 0.0
            cnt = 0

        users_collection.update_one(
            {"_id": ObjectId(serializer.validated_data['rated_user_id'])},
            {"$set": {"rating": avg, "rating_count": cnt}}
        )

        return Response({"message": "Rating submitted successfully!"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def match_resources(request):
    user = get_current_user(request)
    if not user:
        return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    opposite_role = "supplier" if user["role"] == "farmer" else "farmer"
    query = {
        "available": True,
        "user_id": {"$ne": user["_id"]}
    }
    location_filter = {"$regex": user.get("location", ""), "$options": "i"} if user.get("location") else None

    pipeline = [
        {"$match": query},
        {"$lookup": {
            "from": "users",
            "localField": "user_id",
            "foreignField": "_id",
            "as": "user"
        }},
        {"$unwind": "$user"},
        {"$match": {"user.role": opposite_role}},
        {"$sort": {"user.rating": -1}},
        {"$limit": 10}
    ]

    if location_filter:
        pipeline.insert(2, {"$match": {"user.location": location_filter}})

    matches = list(resources_collection.aggregate(pipeline))

    for m in matches:
        m["id"] = str(m["_id"])
        m["user_id"] = str(m["user_id"])
        m["seller_name"] = m["user"]["name"]
        m["seller_rating"] = m["user"]["rating"]
        m["seller_location"] = m["user"]["location"]
        m.pop("_id")
        m.pop("user")

    return Response(matches)

@api_view(['GET'])
def get_stats(request):
    """Get platform statistics"""
    try:
        total_users = users_collection.count_documents({})
        total_resources = resources_collection.count_documents({})
        total_transactions = transactions_collection.count_documents({})
        available_resources = resources_collection.count_documents({"available": True})
        
        # Get top 5 resource types
        pipeline_resources = [
            {"$group": {"_id": "$resource_type", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 5}
        ]
        top_resources = list(resources_collection.aggregate(pipeline_resources))
        
        # Get total transaction value
        pipeline_value = [
            {"$group": {"_id": None, "total": {"$sum": "$total_price"}}}
        ]
        transaction_value = list(transactions_collection.aggregate(pipeline_value))
        total_value = transaction_value[0]["total"] if transaction_value else 0
        
        return Response({
            "total_users": total_users,
            "total_resources": total_resources,
            "available_resources": available_resources,
            "total_transactions": total_transactions,
            "total_transaction_value": total_value,
            "top_resources": top_resources
        })
    except Exception as e:
        return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
