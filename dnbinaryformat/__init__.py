import hexdump
import vstruct
from vstruct.primitives import *






RecordTypeEnumerator = v_enum()

RecordTypeEnumerator.SerializedStreamHeader = 0
RecordTypeEnumerator.ClassWithId = 1
RecordTypeEnumerator.SystemClassWithMembers = 2
RecordTypeEnumerator.ClassWithMembers = 3
RecordTypeEnumerator.SystemClassWithMembersAndTypes = 4
RecordTypeEnumerator.ClassWithMembersAndTypes = 5
RecordTypeEnumerator.BinaryObjectString = 6
RecordTypeEnumerator.BinaryArray = 7
RecordTypeEnumerator.MemberPrimitiveTyped = 8
RecordTypeEnumerator.MemberReference = 9
RecordTypeEnumerator.ObjectNull = 10
RecordTypeEnumerator.MessageEnd = 11
RecordTypeEnumerator.BinaryLibrary = 12
RecordTypeEnumerator.ObjectNullMultiple256 = 13
RecordTypeEnumerator.ObjectNullMultiple = 14
RecordTypeEnumerator.ArraySinglePrimitive = 15
RecordTypeEnumerator.ArraySingleObject = 16
RecordTypeEnumerator.ArraySingleString = 17
RecordTypeEnumerator.MethodCall = 21
RecordTypeEnumerator.MethodReturn = 22


BinaryTypeEnumerator = v_enum()
BinaryTypeEnumerator.Primitive = 0
BinaryTypeEnumerator.String = 1
BinaryTypeEnumerator.Object = 2
BinaryTypeEnumerator.SystemClass = 3
BinaryTypeEnumerator.Class = 4
BinaryTypeEnumerator.ObjectArray = 5
BinaryTypeEnumerator.StringArray = 6
BinaryTypeEnumerator.PrimitiveArray = 7

PrimitiveTypeEnumeration = v_enum()
PrimitiveTypeEnumeration.Boolean = 1
PrimitiveTypeEnumeration.Byte = 2
PrimitiveTypeEnumeration.Char = 3
PrimitiveTypeEnumeration.Unused = 4
PrimitiveTypeEnumeration.Decimal = 5
PrimitiveTypeEnumeration.Double = 6
PrimitiveTypeEnumeration.Int16 = 7
PrimitiveTypeEnumeration.Int32 = 8
PrimitiveTypeEnumeration.Int64 = 9
PrimitiveTypeEnumeration.SByte = 10
PrimitiveTypeEnumeration.Single = 11
PrimitiveTypeEnumeration.TimeSpan = 12
PrimitiveTypeEnumeration.DateTime = 13
PrimitiveTypeEnumeration.UInt16 = 14
PrimitiveTypeEnumeration.UInt32 = 15
PrimitiveTypeEnumeration.UInt64 = 16
PrimitiveTypeEnumeration.Null = 17
PrimitiveTypeEnumeration.String = 18

MessageFlags = v_enum()
MessageFlags.NoArgs = 0x00000001
MessageFlags.ArgsInline = 0x00000002
MessageFlags.ArgsIsArray = 0x00000004
MessageFlags.ArgsInArray = 0x00000008
MessageFlags.NoContext = 0x00000010
MessageFlags.ContextInline = 0x00000020
MessageFlags.ContextInArray = 0x00000040
MessageFlags.MethodSignatureInArray = 0x00000080
MessageFlags.PropertiesInArray = 0x00000100
MessageFlags.NoReturnValue = 0x00000200
MessageFlags.ReturnValueVoid = 0x00000400
MessageFlags.ReturnValueInline = 0x00000800
MessageFlags.ReturnValueInArray = 0x00001000
MessageFlags.ExceptionInArray = 0x00002000
MessageFlags.GenericMethod = 0x00008000


class LengthPrefixedString(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.Length = 0
        self.Value = ''

    def vsParse(self, bytez, offset=0, fast=False):
        pass

    def __repr__(self):
        return 'LengthPrefixedString: %s' % (self.Value)

    def __len__(self):
        return self.Length + 1


class ClassTypeInfo(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.TypeName = LengthPrefixedString()
        self.LibraryId = v_int32()


class SerializationHeaderRecord(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)
        self.RootId = v_int32()
        self.HeaderId = v_int32()
        self.MajorVersion = v_int32()
        self.MinorVersion = v_int32()


class ValueWithCode(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        raise NotImplementedError()


class StringWithCode(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.PrimitiveTypeEnum = v_uint8(enum=PrimitiveTypeEnumeration)
        self.StringValue = LengthPrefixedString()

    def pcb_PrimitiveTypeEnum(self):
        pass


class ArrayOfValueWithCode(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.Length = v_int32()
        self.ListOfValueWithCode = vstruct.VArray()

    def pcb_Length(self):
        pass


class BinaryMethodCall(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumeration)
        self.MessageEnum = v_uint32()  # bitmask=MessageFlags
        self.MethodName = StringValueWithCode()
        self.TypeName = StringValueWithCode()
        raise NotImplementedError()
        # if self.MessageEnum & ContextInline
        self.CallContext = None  # StringValueWithCode
        # if self.MessageEnum & ArgsInline
        self.Args = None  # ArrayOfValueWithCode()


    def pcb_RecordTypeEnum(self):
        pass



# ...


class ClassInfo(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.ObjectId = v_int32()
        self.Name = LengthPrefixedString()
        self.MemberCount = v_int32()
        self.MemberNames = vstruct.VArray()

    def pcb_MemberCount(self):
        pass


class MemberTypeInfo(vstruct.VStruct):
    def __init__(self, member_count=0):
        vstruct.VStruct.__init__(self)
        self.member_count = member_count
        # not precisely correct: should be v_int8, but this has no `enum` kwarg at the moment
        self.BinaryTypeEnums = vstruct.VArray([v_uint8(enum=BinaryTypeEnumerator)] * member_count)
        self.AdditionalInfos = vstruct.VArray()

    def set_member_count(self, member_count):
        pass

    def pcb_BinaryTypeEnums(self):
        pass


class SystemClassWithMembersAndTypes(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)
        self.ClassInfo = ClassInfo()
        self.MemberTypeInfo = MemberTypeInfo(member_count=0)

    def pcb_RecordTypeEnum(self):
        pass

    def pcb_ClassInfo(self):
        pass


class MemberReference(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)
        self.IdRef = v_int32()

    def pcb_RecordTypeEnum(self):
        pass


class BinaryObjectString(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)
        self.ObjectId = v_int32()
        self.Value = LengthPrefixedString()

    def pcb_RecordTypeEnum(self):
        pass


class ObjectNull(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)

    def pcb_RecordTypeEnum(self):
        pass


class MemberPrimitiveTyped(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)
        self.PrimitiveTypeEnum = v_uint8(enum=PrimitiveTypeEnumeration)
        # self.Value = *
        self._eof = v_bytes()

    def pcb_RecordTypeEnum(self):
        pass

    def pcb_PrimitiveTypeEnum(self):
        pass


class ClassWithId(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)
        self.ObjectId = v_int32()
        self.MetadataId = v_int32()

    def pcb_RecordTypeEnum(self):
        pass


class ArrayInfo(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.ObjectId = v_int32()
        self.Length = v_int32()


class ArraySinglePrimitive(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)
        self.ArrayInfo = ArrayInfo()
        self.PrimitiveTypeEnum = v_uint8(enum=PrimitiveTypeEnumeration)
        # self.Value = *
        self._eof = v_bytes()

    def pcb_RecordTypeEnum(self):
        pass

    def pcb_PrimitiveTypeEnum(self):
        pass


class MessageEnd(vstruct.VStruct):
    def __init__(self):
        vstruct.VStruct.__init__(self)
        self.RecordTypeEnum = v_uint8(enum=RecordTypeEnumerator)

    def pcb_RecordTypeEnum(self):
        pass


class SerializedData(vstruct.VArray):
    def __init__(self):
        vstruct.VArray.__init__(self)
        self.count = 0

    def vsParse(self, bytez, offset=0, fast=False):
        pass


def deserialize(buf):
    pass
