from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class Course(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)

@app.post("/courses")
def create_course(course: Course):

    for c in courses:
        if c["code"].lower() == course.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Course code already exists"
            )

    new_course = {
        "id": len(courses) + 1,
        **course.model_dump()
    }

    courses.append(new_course)

    return {
        "message": "Course created successfully",
        "data": new_course
    }

@app.get("/courses")
def get_courses(
    keyword: str | None = None,
    min_fee: float | None = Query(None, ge=0),
    max_fee: float | None = Query(None, ge=0)
):

    result = courses

    if keyword:
        keyword = keyword.lower()

        result = [
            c for c in result
            if keyword in c["name"].lower()
            or keyword in c["code"].lower()
        ]

    if min_fee is not None:
        result = [
            c for c in result
            if c["fee"] >= min_fee
        ]

    if max_fee is not None:
        result = [
            c for c in result
            if c["fee"] <= max_fee
        ]

    return result

@app.get("/courses/{course_id}")
def get_course(course_id: int):

    for course in courses:
        if course["id"] == course_id:
            return course

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )

@app.put("/courses/{course_id}")
def update_course(course_id: int, updated: Course):

    for index, course in enumerate(courses):

        if course["id"] == course_id:

            # Kiểm tra code trùng với khóa học khác
            for c in courses:
                if (
                    c["id"] != course_id
                    and c["code"].lower() == updated.code.lower()
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Course code already exists"
                    )

            courses[index] = {
                "id": course_id,
                **updated.model_dump()
            }

            return {
                "message": "Course updated successfully",
                "data": courses[index]
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):

    for index, course in enumerate(courses):

        if course["id"] == course_id:
            deleted = courses.pop(index)

            return {
                "message": "Course deleted successfully",
                "data": deleted
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )