#!/bin/bash

echo Running in PRODUCTION mode...
exec docker-compose -f docker-compose.yml up --build -d
