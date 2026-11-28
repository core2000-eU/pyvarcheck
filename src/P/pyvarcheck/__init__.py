#Copyright (c) 2026 Benjamin Winter
#This file is part of pyvarcheck which is released under the MIT License.
#See file LICENSE or go to https://github.com/core2000-eU/pyvarcheck for full license details.

#DESCRIPTION
#Easy, high-level var testing for python with auto-conversion features.

#imports
import inspect
import uuid
import ipaddress
import re
import pathlib

#global vars
precomp_regex_1 = re.compile(r"^[a-zA-Z0-9_.]+$") #used often
precomp_regex_2 = re.compile(r"^[a-zA-Z0-9_\-.]+$") #used often
gen_char_limit = 1024**2 #diced; just to have some theoretical yet practical limit
shorten_remove_1_byt = [b"a",b"e",b"i",b"o",b"u",b" "]
shorten_remove_1_str = ["a","e","i","o","u"," "]

#exception types
class pyvarcheck_exc(Exception):
    def __init__(self,error): super().__init__(error); self.error=error; self.is_exception_from_lib_pyvarcheck=True;
    def __str__(self): return f"{self.error}"

#frontend user-facing functions
def utf8(obj_in,convert=False,exc_prepend="",exc_append=""):
    try:
        try:
            helpers.raise_unknown_input_type(obj_in,[bytes,str])
            if isinstance(obj_in, str):     _=obj_in.encode("utf-8",errors="strict")
            elif isinstance(obj_in, bytes): _=obj_in.decode("utf-8",errors="strict").encode("utf-8",errors="strict")
        except Exception as e:              raise pyvarcheck_exc(f"{exc_prepend}cannot encode in UTF-8. encode('utf-8', errors='strict') failed with exception {e.__repr__()}{exc_append}")
        if(convert):                        return obj_in
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def uuid4(obj_in,convert=False,exc_prepend="",exc_append=""):
    try:
        try:
            helpers.raise_unknown_input_type(obj_in,[bytes,str])
            if isinstance(obj_in, bytes):   _=uuid.UUID(bytes=obj_in,version=4)
            elif isinstance(obj_in, str):   _=uuid.UUID(obj_in,version=4)
        except Exception as e:              raise pyvarcheck_exc(f"{exc_prepend}cannot convert to UUID. Operation failed with exception {e.__repr__()}{exc_append}")
        if(convert):
            if isinstance(obj_in, bytes):   return uuid.UUID(bytes=obj_in,version=4)
            elif isinstance(obj_in, str):   return uuid.UUID(obj_in,version=4)
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def arg_name(obj_in,maxlen=128,reservedchars=[],convert=False,exc_prepend="",exc_append=""):
    """
    brief check whether [obj_in] fulfills requirements as argument name: Latin letters, numbers, and only some special chars allowed.
    param [obj_in] STR|BYTES as input
    param [maxlen] INT the max. length of [obj_in]; NOTE: compares against python's len() function, which specifies codepoints for STR and octets for BYTES, not human-readable chars.
    param [reservedchars] LIST(STR|BYTES) a list of STR|BYTES which [obj_in] must not contain
    param [convert] BOOL if False, function returns True; if True, function returns [obj_in]
    param [exc_prepend] STR text to prepend when raising an exception
    param [exc_append] STR text to append when raising an exception
    RAISES  pyvarcheck.pyvarcheck_exc when conditions not met
            any other exception in all other cases, e.g. you provided wrong input data or library-internal exception occured
    """
    try:
        _=helpers.check_utf8_maxlen_reservedchars(obj_in=obj_in,maxlen=maxlen,reservedchars=reservedchars)
        _=helpers.do_regex_match_and_find_err_pos(regex_match=precomp_regex_2,obj_in=obj_in)
        if(convert):            return obj_in
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def generic_name(obj_in,maxlen=128,reservedchars=[],check_printable=True,ignore_newlinesTabs=False,convert=False,exc_prepend="",exc_append=""):
    """
    brief check whether [obj_in] fulfills requirements as a generic name: UTF-8, special chars, numbers, all alphabet letters principally allowed.
    param [obj_in] STR|BYTES as input
    param [maxlen] INT the max. length of [obj_in]; NOTE: compares against python's len() function, which specifies codepoints for STR and octets for BYTES, not human-readable chars.
    param [reservedchars] LIST(STR|BYTES) a list of STR|BYTES which [obj_in] must not contain
    param [check_printable] BOOL if True, check [obj_in] against python's isprintable() which smartly allows characters of all alphabets, numbers etc. but no "hidden" / control chars / special codepoints
    param [ignore_newlinesTabs] BOOL if True, \r,\n, and \t are excluded from [check_printable] check
    param [convert] BOOL if False, function returns True; if True, function returns [obj_in]
    param [exc_prepend] STR text to prepend when raising an exception
    param [exc_append] STR text to append when raising an exception
    RAISES  pyvarcheck.pyvarcheck_exc when conditions not met
            any other exception in all other cases, e.g. you provided wrong input data or library-internal exception occured
    """
    try:
        _=helpers.check_utf8_maxlen_reservedchars(obj_in=obj_in,maxlen=maxlen,reservedchars=reservedchars)
        if(check_printable):    _=helpers.check_is_printable(obj_in=obj_in,ignore_newlinesTabs=ignore_newlinesTabs)
        if(convert):            return obj_in
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def hostname(obj_in,maxlen=64,reservedchars=[],convert=False,exc_prepend="",exc_append=""):
    try:
        _=helpers.check_utf8_maxlen_reservedchars(obj_in=obj_in,maxlen=maxlen,reservedchars=reservedchars)
        _=helpers.do_regex_match_and_find_err_pos(regex_match=precomp_regex_2,obj_in=obj_in)
        if(convert):            return obj_in
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def generic_description(obj_in,maxlen=gen_char_limit,reservedchars=[],re_match=r"",check_printable=True,ignore_newlinesTabs=False,convert=False,exc_prepend="",exc_append=""):
    try:
        _=helpers.check_utf8_maxlen_reservedchars(obj_in=obj_in,maxlen=maxlen,reservedchars=reservedchars)
        if(check_printable):    _=helpers.check_is_printable(obj_in=obj_in,ignore_newlinesTabs=ignore_newlinesTabs)
        if(re_match!=r""):      _=helpers.do_regex_match_and_find_err_pos(regex_match=re_match,obj_in=obj_in) #regex match only when given, it's quite slow
        if(convert):            return obj_in
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def ipv4_addr(obj_in,convert=False,exc_prepend="",exc_append=""):
    try:
        #convert bytes->str if needed
        if isinstance(obj_in, bytes): obj_in=utf8(obj_in=obj_in,convert=True,exc_prepend=exc_prepend,exc_append=exc_append).decode("utf-8",errors="ignore")
        #conver to IP
        try:                    _=ipaddress.IPv4Address(obj_in)
        except Exception as e:  raise pyvarcheck_exc(f"{exc_prepend}not an IPv4 address. ipaddress.IPv4Address(*) failed with exception {e.__repr__()}{exc_append}")
        if(convert):            return ipaddress.IPv4Address(obj_in)
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def ipv6_addr(obj_in,convert=False,exc_prepend="",exc_append=""):
    try:
        #convert bytes->str if needed
        if isinstance(obj_in, bytes): obj_in=utf8(obj_in=obj_in,convert=True,exc_prepend=exc_prepend,exc_append=exc_append).decode("utf-8",errors="ignore")
        #conver to IP
        try:                    _=ipaddress.IPv6Address(obj_in)
        except Exception as e:  raise pyvarcheck_exc(f"{exc_prepend}not an IPv6 address. ipaddress.IPv6Address(*) failed with exception {e.__repr__()}{exc_append}")
        if(convert):            return ipaddress.IPv6Address(obj_in)
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def tcpip_port(obj_in,convert=False,exc_prepend="",exc_append=""):
    try:
        helpers.raise_unknown_input_type(obj_in,[int,str,bytes])
        try:                                                        obj_in_tmp=int(obj_in)
        except Exception as e:                                      raise pyvarcheck_exc(f"{exc_prepend}expected datatype compatible with (convertible to) [int] but got [{type(obj_in).__qualname__}({obj_in})]{exc_append}")
        if( not obj_in_tmp > 0 ) or ( not obj_in_tmp <= 65535 ):    raise pyvarcheck_exc(f"{exc_prepend}expected TCP/IP Port number in range [1-65535]; to make it clear: (0 ≤ x ≤ 65535, x ∈ ℤ){exc_append}")
        if(convert):                                                return int(obj_in)
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def int_minmax(obj_in,value_min,value_max,convert=False,exc_prepend="",exc_append=""):
    try:
        helpers.raise_unknown_input_type(obj_in,[int,str,bytes])
        try:                                                                    obj_in_tmp=int(obj_in)
        except Exception as e:                                                  raise pyvarcheck_exc(f"{exc_prepend}expected datatype compatible with (convertible to) [int] but got [{type(obj_in).__qualname__}({obj_in})]{exc_append}")
        if( not obj_in_tmp >= value_min ) or ( not obj_in_tmp <= value_max ):   raise pyvarcheck_exc(f"{exc_prepend}expected integer value between (incl.) [{value_min}] and (incl.) [{value_max}]; to make it clear: ({value_min} ≤ x ≤ {value_max}, x ∈ ℤ){exc_append}")
        if(convert):                                                            return int(obj_in)
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def bool_compatible(obj_in,convert=False,exc_prepend="",exc_append=""):
    try:
        helpers.raise_unknown_input_type(obj_in,[str,bytes,int,bool])
        dataout=None
        if isinstance(obj_in,int) or isinstance(obj_in,bool):
            _=int_minmax(obj_in=obj_in,value_min=0,value_max=1,exc_prepend=exc_prepend,exc_append=exc_append)
            dataout=bool(obj_in)
        elif isinstance(obj_in,str) or isinstance(obj_in,bytes):
            _=helpers.check_utf8_maxlen_reservedchars(obj_in=obj_in,maxlen=5,reservedchars=[])
            obj_in_tmp=obj_in.lower()
            if isinstance(obj_in_tmp,bytes): obj_in_tmp=obj_in_tmp.decode("utf-8",errors="ignore")
            match obj_in_tmp:
                case "true": dataout=True
                case "false": dataout=False
                case "1": dataout=True
                case "0": dataout=False
                case _: raise pyvarcheck_exc(f"{exc_prepend}expected value convertable to bool. Either integer [0|1] or str ['true'|'false'] but got [{type(obj_in).__qualname__}({obj_in})]{exc_append}")
        if(dataout==None): raise Exception(f"internal exception: unexpected value [None] for var [dataout]. Please report. For debugging: [obj_in]={obj_in}, [exc_prepend]={exc_prepend}, [exc_append]={exc_append}, [convert]={convert}; end of debug")
        if(convert): return bool(dataout)
        return True
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
def shorten(obj_in,maxlen=gen_char_limit,reservedchars=[],exc_prepend="",exc_append=""):
    """
    brief shorten [obj_in] smartly; only works for latin alphabet chars
    param [obj_in] STR|BYTES as input
    param [maxlen] INT the max. length of the returned object; NOTE: compares against python's len() function, which specifies codepoints for STR and octets for BYTES, not human-readable chars.
    param [reservedchars] LIST(STR|BYTES) a list of STR|BYTES which output must not contain
    param [exc_prepend] STR text to prepend when raising an exception
    param [exc_append] STR text to append when raising an exception
    """
    try:
        helpers.raise_unknown_input_type(obj_in,[str,bytes])
        if isinstance(obj_in,bytes):
            for letter in shorten_remove_1_byt: obj_in=obj_in.replace( letter.lower(),b"" ).replace( letter.upper(),b"" )
            for letter in reservedchars:
                if isinstance(letter,str): letter=letter.encode("utf-8",errors="ignore")
                obj_in=obj_in.replace( letter.lower(),b"" ).replace( letter.upper(),b"" )
            return obj_in[:maxlen+1]
        elif isinstance(obj_in,str):
            for letter in shorten_remove_1_str: obj_in=obj_in.replace( letter.lower(),"" ).replace( letter.upper(),"" )
            for letter in reservedchars:
                if isinstance(letter,bytes): letter=letter.decode("utf-8",errors="ignore")
                obj_in=obj_in.replace( letter.lower(),"" ).replace( letter.upper(),"" )
            return obj_in[:maxlen+1]
    except Exception as e: helpers.raise_exc_properly(exc=e,funcname=inspect.currentframe().f_code.co_name,exc_prepend=exc_prepend,exc_append=exc_append)
    
#backend functions
class helpers:
    def check_utf8_maxlen_reservedchars(obj_in,maxlen,reservedchars):
        _=utf8(obj_in=obj_in,exc_prepend="",exc_append="")
        if( len(obj_in) > maxlen ): raise pyvarcheck_exc(f"max length is [{maxlen}] but actual length is [{len(obj_in)}]")
        for reservedchar in reservedchars:
            if( isinstance(obj_in,str) and isinstance(reservedchar,bytes) ): reservedchar=reservedchar.decode("utf-8",errors="ignore")
            elif( isinstance(obj_in,bytes) and isinstance(reservedchar,str) ): reservedchar=reservedchar.encode("utf-8",errors="ignore")
            if( reservedchar in obj_in ):
                _pos = obj_in.find(reservedchar)
                raise pyvarcheck_exc(f"position [{_pos}] contains char that is in 'reservedchars' list. position is 0-based. char in question is '{reservedchar}', 'reservedchars' list is {reservedchars}")
        return True
    def do_regex_match_and_find_err_pos(regex_match,obj_in):
        helpers.raise_unknown_input_type(obj_in,[bytes,str])
        if isinstance(obj_in, bytes): obj_in=utf8(obj_in=obj_in,convert=True,exc_prepend="",exc_append="").decode("utf-8",errors="ignore")
        if( not bool(re.match(regex_match, obj_in)) ):
            for i, char in enumerate(obj_in):
                if( not bool(re.match(regex_match, char)) ):
                    raise pyvarcheck_exc(f"contains invalid char (byte value 0x{char.encode("utf-8",errors="ignore").hex()}) at position [{i}]. re.match(r'{regex_match}') failed. position is 0-based")
        return True;
    def check_is_printable(obj_in,ignore_newlinesTabs):
        obj_in_tmp=obj_in
        if isinstance(obj_in_tmp, bytes): obj_in_tmp=utf8(obj_in=obj_in_tmp,convert=True,exc_prepend="",exc_append="").decode("utf-8",errors="ignore")
        if(ignore_newlinesTabs): obj_in_tmp=obj_in_tmp.replace("\r","").replace("\n","").replace("\t","")
        if not obj_in_tmp.isprintable(): raise pyvarcheck_exc(f"contains non-printable codepoints, not allowed")
        return obj_in
    def raise_exc_properly(exc,funcname,exc_prepend="",exc_append=""):
        if isinstance(exc,pyvarcheck_exc):
            raise type(exc)(f"{exc_prepend}{type(exc).__qualname__}('{exc}'){exc_append}") from exc #raise the same orig. exception type with prepended and appended message
        else:
            tb = exc.__traceback__
            while tb.tb_next:
                tb = tb.tb_next
            line_number = tb.tb_lineno
            absolute_path = pathlib.Path(tb.tb_frame.f_code.co_filename).resolve()
            addl_file_info=f" at file {absolute_path}, line {line_number}"
            raise type(exc)(f"{exc_prepend}lib pyvarcheck: function {funcname}() raised internal Exception {type(exc).__qualname__}('{exc}') {addl_file_info}{exc_append}") from exc #raise the same orig. exception type with prepended and appended message
    def raise_unknown_input_type(obj_in,allowed=[]):
        for type_ in allowed:
            if isinstance(obj_in,type_): break;
        else:
            #prepare
            type_objin=type(obj_in).__name__
            type_allowed=[i.__name__ for i in allowed]
            #raise
            raise pyvarcheck_exc(f"unknown input type '{type_objin}'. Allowed types are {type_allowed}")
