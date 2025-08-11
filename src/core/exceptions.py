from fastapi import HTTPException
from starlette import status

EntityAlreadyExists = HTTPException(status.HTTP_400_BAD_REQUEST, "Entity already exists")

EntityNotFound = HTTPException(status.HTTP_404_NOT_FOUND, "Entity not found")

NotEnoughPermission = HTTPException(status.HTTP_403_FORBIDDEN, "Not enough permission!")

Unauthorized = HTTPException(status.HTTP_401_UNAUTHORIZED, "Refresh token missing!")

UnexpectedTokenType = HTTPException(status.HTTP_400_BAD_REQUEST, "Unexpected token type")

InvalidVerificationCode = HTTPException(status.HTTP_400_BAD_REQUEST, 'Invalid verification code')
