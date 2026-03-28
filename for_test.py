import requests
import random

BASE_URL = "http://127.0.0.1:8217"
TEST_SLUG = "test-2"

users = [
    {"username": "user1", "password": "123456", "chance": 0.9},
    {"username": "user2", "password": "123456", "chance": 0.5},
    {"username": "user3", "password": "123456", "chance": 0.2},
]


def login(user):
    res = requests.post(f"{BASE_URL}/users/login/", json={
        "username": user["username"],
        "password": user["password"]
    })
    return res.json()["access"]


def get_test(token):
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{BASE_URL}/test/tests/{TEST_SLUG}/", headers=headers)
    return res.json()


def start_test(token):
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.post(f"{BASE_URL}/test/tests/{TEST_SLUG}/start/", headers=headers)
    return res.json()["user_test_id"]


def submit_answer(token, user_test_id, question, chance):
    headers = {"Authorization": f"Bearer {token}"}

    # to‘g‘ri variantni topamiz
    correct_option = next(o for o in question["options"] if o["is_true"])

    # noto‘g‘ri variantlar
    wrong_options = [o for o in question["options"] if not o["is_true"]]

    # chance ga qarab tanlaymiz
    if random.random() < chance:
        option = correct_option
    else:
        option = random.choice(wrong_options)

    data = {
        "user_test": user_test_id,
        "question": question["uuid"],
        "option": option["uuid"],
    }

    res = requests.post(f"{BASE_URL}/test/tests/answer/", json=data, headers=headers)

    if res.status_code != 200:
        print("❌ Answer error:", res.text)


def finish_test(token, user_test_id):
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.post(f"{BASE_URL}/test/tests/{user_test_id}/finish/", headers=headers)

    if res.status_code != 200:
        print("❌ Finish error:", res.text)


def simulate(user):
    print(f"\n🔥 {user['username']} (chance={user['chance']})")

    token = login(user)
    test = get_test(token)
    user_test_id = start_test(token)

    for q in test["questions"]:
        submit_answer(token, user_test_id, q, user["chance"])

    finish_test(token, user_test_id)
    print("✅ done")


if __name__ == "__main__":
    for u in users:
        simulate(u)