import argparse
from copy import deepcopy
from datetime import datetime, timezone
import fcntl
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
from unicodedata import normalize
from urllib.parse import quote, urlencode, urlsplit
from zoneinfo import ZoneInfo


GATEWAY = "https://api-gateway.coupang.com"
MARKETPLACE = "/v2/providers/seller_api/apis/api/v1/marketplace"
PRODUCTS = MARKETPLACE + "/seller-products"
LOGISTICS = "/v2/providers/marketplace_openapi/apis/api/v2/vendor/shipping-place/outbound"
DEFAULT_CREDENTIALS = Path.home() / ".config/coupang-wing-upload/credentials.json"


class WingError(Exception):
    pass


class WingRejected(WingError):
    pass


def authorization(keys, signed_date, method, path, query):
    message = (signed_date + method + path + query).encode()
    signature = hmac.digest(keys["secret_key"].encode(), message, "sha256").hex()
    return (
        f"CEA algorithm=HmacSHA256, access-key={keys['access_key']}, "
        f"signed-date={signed_date}, signature={signature}"
    )


def read_credentials(path):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), encoding="utf-8") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600:
            raise WingError("자격 증명 파일은 현재 사용자 소유의 권한 0600 파일이어야 합니다.")
        keys = json.load(stream)
    require_text(keys, ("vendor_id", "access_key", "secret_key"))
    return keys


def response_succeeded(status, path, response):
    if not status.startswith("2") or not isinstance(response, dict):
        return False
    if path == LOGISTICS and isinstance(response.get("content"), list):
        return True
    return response.get("code") in ("SUCCESS", "200", 200)


def call_api(keys, method, path, query=None, body=None):
    query_string = urlencode(query or {})
    date = datetime.now(timezone.utc).strftime("%y%m%dT%H%M%SZ")
    header = authorization(keys, date, method, path, query_string)
    config = "header = " + json.dumps("Authorization: " + header) + "\n"
    if body is not None:
        config += 'header = "Content-Type: application/json"\n'
        config += "data-binary = " + json.dumps(json.dumps(body, ensure_ascii=False), ensure_ascii=False) + "\n"
    url = GATEWAY + path + ("?" + query_string if query_string else "")
    result = subprocess.run(
        ["curl", "-q", "-4", "--noproxy", "*", "--proto", "=https", "--silent",
         "--connect-timeout", "8", "--max-time", "35", "--request", method,
         "--config", "-", "--write-out", "\n%{http_code}", url],
        input=config, capture_output=True, encoding="utf-8", check=False,
    )
    if result.returncode:
        raise WingError(f"쿠팡 API 전송 실패 (curl {result.returncode})")
    raw, _, status = result.stdout.rpartition("\n")
    try:
        response = json.loads(raw)
    except ValueError as error:
        raise WingError(f"쿠팡 API 응답 확인 필요 (HTTP {status})") from error
    if response_succeeded(status, path, response):
        return response
    if not isinstance(response, dict):
        raise WingError(f"쿠팡 API 응답 확인 필요 (HTTP {status})")
    message = str(response.get("message") or response.get("code") or "응답 확인 필요")
    for name in ("access_key", "secret_key"):
        message = message.replace(keys[name], "[가림]")
    error_type = WingRejected if status in ("400", "401", "403", "404", "422") else WingError
    raise error_type(f"쿠팡 API HTTP {status} · {message[:450]}")


def require_text(record, names):
    missing = [name for name in names if not isinstance(record.get(name), str) or not record[name].strip()]
    if missing:
        raise WingError("확인값 필요 · " + ", ".join(missing))


def require_number(record, name, minimum):
    value = record.get(name)
    if type(value) is not int or value < minimum:
        raise WingError(f"{name} 확인값 필요 · {minimum} 이상의 정수")
    return value


def asset_url(value, maximum_length=None, published_urls=None):
    if isinstance(value, str):
        value = (published_urls or {}).get(value, value)
        parsed = urlsplit(value)
        if parsed.scheme in ("http", "https") and parsed.hostname and parsed.username is None and parsed.port in (None, 80, 443):
            if maximum_length and len(value) > maximum_length:
                raise WingError(f"이미지 주소 길이는 {maximum_length}자 이내여야 합니다.")
            return value
        if not parsed.scheme:
            raise WingError(f"이미지 공개 링크 확인 필요 · {value}")
    raise WingError("쿠팡이 접근할 수 있는 이미지 URL이 필요합니다.")


def build_draft(source, published_images=None):
    payload = deepcopy(source)
    published_urls = {}
    if published_images is not None:
        if not isinstance(published_images, list):
            raise WingError("공개 이미지 목록에 raengol publish --json 결과를 사용해 주세요.")
        for image in published_images:
            require_text(image, ("path", "url"))
            path, url = image["path"], asset_url(image["url"])
            if urlsplit(url).scheme != "https":
                raise WingError(f"랭올 공개 이미지의 HTTPS 주소 확인 필요 · {path}")
            if path in published_urls and published_urls[path] != url:
                raise WingError(f"동일 파일에 서로 다른 공개 링크가 있습니다 · {path}")
            published_urls[path] = url
    if payload.get("requested") is True:
        raise WingError("임시저장 요청에는 requested=false를 사용합니다.")
    require_number(payload, "displayCategoryCode", 1)
    require_text(payload, ("displayProductName", "vendorUserId", "deliveryMethod", "deliveryCompanyCode",
                           "deliveryChargeType", "remoteAreaDeliverable", "unionDeliveryType",
                           "afterServiceInformation", "afterServiceContactNumber", "returnCenterCode",
                           "returnChargeName", "companyContactNumber", "returnZipCode", "returnAddress"))
    for name in ("deliveryCharge", "deliveryChargeOnReturn", "returnCharge"):
        require_number(payload, name, 0)
    if payload["deliveryChargeType"] == "CONDITIONAL_FREE":
        require_number(payload, "freeShipOverAmount", 1)
    if payload["unionDeliveryType"] == "UNION_DELIVERY":
        require_text(payload, ("outboundShippingPlaceCode",))
    payload["requested"] = False
    payload.setdefault("brand", "GENERIC")
    payload["manufacture"] = payload.get("manufacture") or "옐로픽 협력사"
    payload.setdefault("sellerProductName", payload["displayProductName"])
    payload.setdefault("saleStartedAt", datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%dT%H:%M:%S"))
    payload.setdefault("saleEndedAt", "2099-12-31T00:00:00")
    payload.setdefault("returnAddressDetail", "")
    for name in ("sellerProductName", "displayProductName"):
        if not 0 < len(payload[name]) <= 100:
            raise WingError(f"{name} 확인값 필요 · 100자 이내")
    items = payload.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 200:
        raise WingError("판매할 옵션을 1개 이상 입력해 주세요.")
    skus = set()
    for item in items:
        require_text(item, ("itemName", "externalVendorSku"))
        if item["externalVendorSku"] in skus:
            raise WingError("옵션별 externalVendorSku는 서로 달라야 합니다.")
        skus.add(item["externalVendorSku"])
        sale_price = require_number(item, "salePrice", 1)
        require_number(item, "maximumBuyCount", 0)
        require_number(item, "unitCount", 1)
        normal_price = sale_price * 2
        item.setdefault("originalPrice", normal_price)
        compare_price = require_number(item, "originalPrice", sale_price)
        evidence = item.pop("originalPriceEvidence", None)
        if compare_price not in (sale_price, normal_price) and not (isinstance(evidence, str) and evidence.strip()):
            raise WingError("할인율 기준가의 근거를 확인해 주세요.")
        for name in ("attributes", "notices", "certifications"):
            if not item.get(name):
                raise WingError(f"{item['itemName']} 항목의 {name} 확인값이 필요합니다.")
        for notice in item["notices"]:
            name = notice.get("noticeCategoryDetailName")
            if name == "제조자(수입자)" and not notice.get("content"):
                notice["content"] = f"{payload['manufacture']} (수입자: 옐로픽)"
            if name == "소재" and isinstance(notice.get("content"), str):
                notice["content"] = notice["content"].removesuffix("(공급처 표기)").rstrip()
        for name, default in (
            ("maximumBuyForPerson", 0), ("maximumBuyForPersonPeriod", 1), ("outboundShippingTimeDay", 3),
            ("adultOnly", "EVERYONE"), ("taxType", "TAX"),
            ("parallelImported", "NOT_PARALLEL_IMPORTED"), ("overseasPurchased", "NOT_OVERSEAS_PURCHASED"),
            ("pccNeeded", "false"), ("offerCondition", "NEW"),
        ):
            item.setdefault(name, default)
        item.setdefault("autoPricingInfo", {"active": False})
        tags = list(dict.fromkeys(tag.strip() for tag in item.get("searchTags", []) if tag.strip()))
        if len(tags) > 20 or any(len(tag) > 20 for tag in tags):
            raise WingError("검색어는 각각 20자 이내로 최대 20개까지 입력합니다.")
        item["searchTags"] = tags
        representative = item.pop("representativeImage", None)
        additional = item.pop("additionalImages", [])
        if len(additional) > 9:
            raise WingError("추가 이미지는 최대 9장까지 입력합니다.")
        item["images"] = [
            {"imageOrder": order, "imageType": "REPRESENTATION" if order == 0 else "DETAIL",
             "vendorPath": asset_url(url, 200, published_urls)}
            for order, url in enumerate([representative, *additional])
        ]
        details = item.pop("detailImages", [])
        if not details:
            raise WingError("순서대로 배치할 상세 이미지 URL이 필요합니다.")
        item["contents"] = [
            {"contentsType": "IMAGE_NO_SPACE", "contentDetails": [
                {"detailType": "IMAGE", "content": asset_url(url, published_urls=published_urls)},
            ]}
            for url in details
        ]
    return payload


def validate_category(payload, metadata):
    attributes = {entry["attributeTypeName"]: entry for entry in metadata["attributes"]}
    notice_groups = {entry["noticeCategoryName"]: entry for entry in metadata["noticeCategories"]}
    certifications = {entry["certificationType"]: entry for entry in metadata["certifications"]}
    for item in payload["items"]:
        values = {entry["attributeTypeName"]: entry["attributeValueName"] for entry in item["attributes"]}
        required_groups = {}
        for name, rule in attributes.items():
            if rule.get("required") == "MANDATORY":
                group = rule.get("groupNumber", "NONE")
                required_groups.setdefault(name if group == "NONE" else group, set()).add(name)
        for group in required_groups.values():
            if len(group.intersection(values)) != 1:
                raise WingError("필수 구매옵션 확인 필요 · " + ", ".join(sorted(group)))
        if len(values) != len(item["attributes"]):
            raise WingError("같은 옵션 항목에 값을 하나만 입력해 주세요.")
        for entry in item["attributes"]:
            name, value = entry["attributeTypeName"], entry["attributeValueName"]
            rule = attributes.get(name)
            if not rule or not isinstance(value, str) or not value.strip():
                raise WingError(f"카테고리 옵션 확인 필요 · {name}")
            if rule.get("exposed") in ("NONE", "EXPOSED"):
                entry["exposed"] = rule["exposed"]
            if rule.get("inputType") == "SELECT" and value not in rule.get("inputValues", []):
                raise WingError(f"카테고리 허용값 확인 필요 · {name}")
            units = rule.get("usableUnits") or []
            if rule.get("dataType") == "NUMBER" and units:
                choices = "|".join(re.escape(unit) for unit in units)
                if not re.fullmatch(r"\d+(?:\.\d+)?\s*(?:" + choices + ")", value):
                    raise WingError(f"카테고리 수치와 단위 확인 필요 · {name}")
        notice_category = item["notices"][0]["noticeCategoryName"]
        if notice_category not in notice_groups:
            raise WingError(f"카테고리 상품정보제공고시 확인 필요 · {notice_category}")
        notices = {}
        for notice in item["notices"]:
            require_text(notice, ("noticeCategoryDetailName", "content"))
            if notice["noticeCategoryName"] != notice_category:
                raise WingError("옵션당 상품정보제공고시 양식을 하나 선택해 주세요.")
            notices[notice["noticeCategoryDetailName"]] = notice["content"]
        for rule in notice_groups[notice_category]["noticeCategoryDetailNames"]:
            name = rule["noticeCategoryDetailName"]
            if rule.get("required") == "MANDATORY" and name not in notices:
                raise WingError(f"필수 상품정보제공고시 확인 필요 · {name}")
        for entry in item["certifications"]:
            kind = entry["certificationType"]
            if kind not in certifications:
                raise WingError(f"카테고리 인증 정보 확인 필요 · {kind}")
            if certifications[kind].get("dataType") == "CODE":
                require_text(entry, ("certificationCode",))
        given = {entry["certificationType"] for entry in item["certifications"]}
        for kind, rule in certifications.items():
            if rule.get("required") == "MANDATORY" and kind not in given:
                raise WingError(f"필수 인증 정보 확인 필요 · {kind}")
    documents = {entry["templateName"] for entry in payload.get("requiredDocuments", [])}
    for rule in metadata.get("requiredDocumentNames", []):
        if rule.get("required") == "MANDATORY" and rule["templateName"] not in documents:
            raise WingError(f"필수 구비서류 확인 필요 · {rule['templateName']}")


def comparable_name(value):
    return "".join(normalize("NFKC", value).casefold().split())


def save_draft(api, payload, vendor_id):
    if payload.get("requested") is not False:
        raise WingError("임시저장 요청에는 requested=false를 사용합니다.")
    if payload.get("vendorId", vendor_id) != vendor_id:
        raise WingError("입력 업체코드와 API 키의 업체코드가 일치해야 합니다.")
    name = payload["sellerProductName"]
    query = {"vendorId": vendor_id, "sellerProductName": name[:20], "maxPerPage": 100}
    wanted = comparable_name(name)
    seen_tokens = set()
    while True:
        matches = api("GET", PRODUCTS, query)
        for product in matches.get("data") or []:
            if comparable_name(product.get("sellerProductName") or "") == wanted:
                raise WingError(f"같은 등록상품명이 이미 있습니다 · {product['sellerProductId']}")
        token = matches.get("nextToken")
        if not token:
            break
        if token in seen_tokens:
            raise WingError("중복 조회의 다음 페이지를 확인할 수 없습니다.")
        seen_tokens.add(token)
        query["nextToken"] = token
    for item in payload["items"]:
        sku = quote(item["externalVendorSku"], safe="")
        summary = api("GET", PRODUCTS + "/external-vendor-sku-codes/" + sku)
        if summary.get("data"):
            raise WingError(f"이미 등록된 옵션 SKU · {item['externalVendorSku']}")
    created = api("POST", PRODUCTS, body=payload | {"vendorId": vendor_id})
    product_id = created.get("data")
    if not product_id:
        raise WingError("생성 응답의 등록상품 ID를 확인할 수 없습니다. 재호출 전에 기존 상품을 조회해 주세요.")
    try:
        product_path = f"{PRODUCTS}/{int(product_id)}"
        for delay in (0, 1, 3, 6):
            if delay:
                time.sleep(delay)
            saved = api("GET", product_path)["data"] or {}
            if saved.get("requested") is True:
                break
            if saved.get("statusName") in ("임시저장", "SAVED"):
                return saved
    except (KeyError, TypeError, ValueError, WingError) as error:
        raise WingError(f"저장 응답에서 상품 ID {product_id}을 받았습니다. 재조회가 필요합니다.") from error
    raise WingError(f"등록상품 ID {product_id}의 임시저장 상태를 확인해 주세요.")


def post_once(request, journal, method, path, query=None, body=None):
    if method != "POST":
        return request(method, path, query, body)
    name = comparable_name(body["sellerProductName"])
    vendor_id = body["vendorId"]
    skus = {item["externalVendorSku"] for item in body["items"]}
    identity = json.dumps([vendor_id, name], ensure_ascii=False)
    marker = journal / (hashlib.sha256(identity.encode()).hexdigest() + ".json")
    for previous_marker in journal.glob("*.json"):
        previous = json.loads(previous_marker.read_text(encoding="utf-8"))
        if previous.get("vendorId") == vendor_id and (
            previous.get("name") == name or skus.intersection(previous.get("skus", []))
        ):
            raise WingError("같은 상품의 이전 저장 요청이 있습니다. 응답 기록과 상품 조회 결과를 확인해 주세요.")
    record = {"state": "pending", "vendorId": vendor_id, "name": name, "skus": sorted(skus)}
    try:
        with marker.open("x", encoding="utf-8") as stream:
            json.dump(record, stream)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError as error:
        raise WingError("같은 상품의 이전 저장 요청이 있습니다. 응답 기록과 상품 조회 결과를 확인해 주세요.") from error
    try:
        result = request(method, path, query, body)
    except WingRejected:
        marker.unlink()
        raise
    record.update(state="acknowledged", sellerProductId=result.get("data"))
    marker.write_text(json.dumps(record), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description="쿠팡 판매자 배송 상품 조회와 임시저장")
    parser.add_argument("--credentials", type=Path, default=DEFAULT_CREDENTIALS)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "save-draft"):
        command = commands.add_parser(name)
        command.add_argument("input", type=Path)
        command.add_argument("--published-images", type=Path, help="raengol publish --json 결과")
    commands.add_parser("list").add_argument("name", nargs="?", default="")
    commands.add_parser("get").add_argument("product_id", type=int)
    commands.add_parser("category-list")
    commands.add_parser("category-meta").add_argument("code", type=int)
    commands.add_parser("outbound")
    commands.add_parser("returns")
    args = parser.parse_args()
    try:
        if args.command in ("prepare", "save-draft"):
            published_images = None
            if args.published_images:
                published_images = json.loads(args.published_images.read_text(encoding="utf-8-sig"))
            payload = build_draft(json.loads(args.input.read_text(encoding="utf-8-sig")), published_images)
        if args.command == "prepare":
            result = payload
        else:
            keys = read_credentials(args.credentials)
            vendor_id = keys["vendor_id"]

            def request(method, path, query=None, body=None):
                return call_api(keys, method, path, query, body)

            if args.command == "save-draft":
                category = payload["displayCategoryCode"]
                response = request("GET", MARKETPLACE + f"/meta/category-related-metas/display-category-codes/{category}")
                validate_category(payload, response["data"])
                journal = args.credentials.parent / "draft-requests"
                journal.mkdir(mode=0o700, exist_ok=True)
                with (journal / "save.lock").open("a") as lock:
                    fcntl.flock(lock, fcntl.LOCK_EX)
                    result = save_draft(
                        lambda method, path, query=None, body=None: post_once(request, journal, method, path, query, body),
                        payload, vendor_id,
                    )
            elif args.command == "list":
                query = {"vendorId": vendor_id, "maxPerPage": 100}
                if args.name:
                    query["sellerProductName"] = args.name[:20]
                result = request("GET", PRODUCTS, query)
            elif args.command == "get":
                result = request("GET", f"{PRODUCTS}/{args.product_id}")
            elif args.command == "category-list":
                result = request("GET", MARKETPLACE + "/meta/display-categories")
            elif args.command == "category-meta":
                result = request("GET", MARKETPLACE + f"/meta/category-related-metas/display-category-codes/{args.code}")
            elif args.command == "outbound":
                result = request("GET", LOGISTICS, {"pageNum": 1, "pageSize": 50})
            else:
                returns = f"/v2/providers/openapi/apis/api/v5/vendors/{quote(vendor_id, safe='')}/returnShippingCenters"
                result = request("GET", returns, {"pageNum": 1, "pageSize": 50})
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (WingError, OSError, ValueError, TypeError, KeyError) as error:
        print(f"확인 필요 · {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
