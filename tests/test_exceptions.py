from barry.exceptions import (
    BarryArgumentException,
    BarryConversionException,
    BarryDFException,
    BarryExportException,
    BarryFileException,
)


def test_exception_types_are_distinct():
    assert issubclass(BarryFileException, Exception)
    assert issubclass(BarryConversionException, Exception)
    assert issubclass(BarryExportException, Exception)
    assert issubclass(BarryDFException, Exception)
    assert issubclass(BarryArgumentException, Exception)
