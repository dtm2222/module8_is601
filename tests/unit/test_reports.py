from types import SimpleNamespace
from app.crud import summarize_calculations


# Test statistics with saved calculations
def test_report_statistics():
    calculations = [
        SimpleNamespace(a=10, b=5, type="Add", result=15),
        SimpleNamespace(a=20, b=5, type="Multiply", result=100),
        SimpleNamespace(a=8, b=2, type="Add", result=10)
    ]

    report = summarize_calculations(calculations)

    assert report["total_calculations"] == 3
    assert report["average_result"] == 41.67
    assert report["average_operand_a"] == 12.67
    assert report["average_operand_b"] == 4.0
    assert report["most_used_operation"] == "Add"

    assert report["operation_counts"] == {
        "Add": 2,
        "Sub": 0,
        "Multiply": 1,
        "Divide": 0
    }


# Test statistics when a user has no calculations
def test_empty_report():
    report = summarize_calculations([])

    assert report["total_calculations"] == 0
    assert report["average_result"] == 0
    assert report["average_operand_a"] == 0
    assert report["average_operand_b"] == 0
    assert report["most_used_operation"] is None
    assert sum(report["operation_counts"].values()) == 0


# Test subtraction and division statistics
def test_report_operation_types():
    calculations = [
        SimpleNamespace(a=10, b=5, type="Sub", result=5),
        SimpleNamespace(a=20, b=4, type="Divide", result=5),
        SimpleNamespace(a=30, b=5, type="Divide", result=6)
    ]

    report = summarize_calculations(calculations)

    assert report["total_calculations"] == 3
    assert report["average_result"] == 5.33
    assert report["most_used_operation"] == "Divide"
    assert report["operation_counts"]["Divide"] == 2
    assert report["operation_counts"]["Sub"] == 1


# Verify report statistics using saved database records


