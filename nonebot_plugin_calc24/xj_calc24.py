import re
import random
import ast
import operator
from .file_handle import file_handle

file_handle = file_handle()

legal_data_array = file_handle.file_reading("calc24-data.json", "data")
if legal_data_array is None:
    raise ValueError("文件读取错误")
else:
    new_continuous_legal_data = {tuple(arr): None for arr in legal_data_array}


def check_if_in_dict(array):
    key_tuple = tuple(array)
    return key_tuple in new_continuous_legal_data


# 生成随机数函数
def random_number_generator():
    intdata = [1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 8, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 11, 11, 11, 11, 12, 12, 12, 12, 13, 13, 13, 13]
    a_data = random.sample(intdata, 4)
    if check_if_in_dict(a_data):
        return random.sample(intdata, 4)
    return a_data


def paixu(sort_array):
    return sorted(sort_array, reverse=True)


def regular_expression(regular, string):
    matching_result = re.findall(regular, string)
    if matching_result:
        return True
    return False


ALLOWED_BINOPS = {
    ast.Add: operator.add,       # +
    ast.Sub: operator.sub,       # -
    ast.Mult: operator.mul,      # *
    ast.Div: operator.truediv,   # /
}

ALLOWED_UNARYOPS = {
    ast.UAdd: operator.pos,      # +
    ast.USub: operator.neg,      # -
}


def e_eval(expr):
    # 将表达式解析为 AST
    tree = ast.parse(expr, mode='eval')

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)

        if isinstance(node, ast.BinOp):
            if type(node.op) not in ALLOWED_BINOPS:
                raise ValueError(f"不允许的二元运算符: {type(node.op).__name__}")
            left = _eval(node.left)
            right = _eval(node.right)
            return ALLOWED_BINOPS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp):
            if type(node.op) not in ALLOWED_UNARYOPS:
                raise ValueError(f"不允许的一元运算符: {type(node.op).__name__}")
            operand = _eval(node.operand)
            return ALLOWED_UNARYOPS[type(node.op)](operand)

        if isinstance(node, ast.Constant):
            return node.value

        raise ValueError(f"不允许的表达式类型: {type(node).__name__}")

    return _eval(tree.body)


class xj_calc24:
    def calc_a_main(self):
        return random_number_generator()

    def calc_b_main(self, equation, array):

        regular_a = r'(?:[+\-*/]{2})'
        if regular_expression(regular_a, equation):
            return 'CONTINUOUS_OPERATOR'

        plain_english_text = equation.replace('（', '(').replace('）', ')')
        numbers_str = re.findall(r'\d+', plain_english_text)
        numbers_int = [int(num) for num in numbers_str]
        if paixu(numbers_int) != paixu(array):
            return 'NO'

        try:
            if e_eval(plain_english_text) == 24:
                return
        except ValueError:
            return 'NO'

        return 'ERROR'
