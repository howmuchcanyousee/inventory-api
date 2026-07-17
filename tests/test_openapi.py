from django.conf import settings
from drf_spectacular.generators import SchemaGenerator


def get_parameter_names(schema: dict, path: str) -> set[str]:
    return {
        parameter["name"] for parameter in schema["paths"][path]["get"]["parameters"]
    }


def test_openapi_documents_list_query_parameters() -> None:
    schema = SchemaGenerator().get_schema(request=None, public=True)

    assert get_parameter_names(schema, "/api/customers/") >= {
        "ordering",
        "page",
        "search",
    }
    assert get_parameter_names(schema, "/api/products/") >= {
        "is_active",
        "ordering",
        "page",
        "search",
    }
    assert get_parameter_names(schema, "/api/orders/") >= {
        "customer",
        "ordering",
        "page",
        "status",
    }
    assert get_parameter_names(schema, "/api/tasks/") >= {
        "assigned_to",
        "customer",
        "order",
        "ordering",
        "page",
        "priority",
        "status",
    }


def test_openapi_uses_jwt_bearer_and_global_pagination() -> None:
    schema = SchemaGenerator().get_schema(request=None, public=True)
    jwt_auth = schema["components"]["securitySchemes"]["jwtAuth"]

    assert jwt_auth["type"] == "http"
    assert jwt_auth["scheme"] == "bearer"
    assert jwt_auth["bearerFormat"] == "JWT"
    assert settings.REST_FRAMEWORK["PAGE_SIZE"] == 20
