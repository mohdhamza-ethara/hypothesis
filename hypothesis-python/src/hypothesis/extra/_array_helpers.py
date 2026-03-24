import re
from types import EllipsisType
from typing import NamedTuple
from hypothesis import assume, strategies as st
from hypothesis.errors import InvalidArgument
from hypothesis.internal.conjecture.utils import _calc_p_continue
from hypothesis.internal.coverage import check_function
from hypothesis.internal.validation import check_type, check_valid_interval
from hypothesis.strategies._internal.utils import defines_strategy
from hypothesis.utils.conventions import UniqueIdentifier, not_set
__all__ = ['NDIM_MAX', '_BIE', 'BasicIndex', 'BasicIndexStrategy', 'BroadcastableShapes', 'MutuallyBroadcastableShapesStrategy', 'Shape', '_BIENoEllipsis', '_BIENoEllipsisNoNewaxis', '_BIENoNewaxis', 'array_shapes', 'broadcastable_shapes', 'check_argument', 'check_valid_dims', 'mutually_broadcastable_shapes', 'order_check', 'valid_tuple_axes']
Shape = tuple[int, ...]
_BIE = int | slice | None | EllipsisType
_BIENoEllipsis = int | slice | None
_BIENoNewaxis = int | slice | EllipsisType
_BIENoEllipsisNoNewaxis = int | slice
BasicIndex = _BIE | tuple[_BIE, ...]

class BroadcastableShapes(NamedTuple):
    input_shapes: tuple[Shape, ...]
    result_shape: Shape

@check_function
def check_argument(condition, fail_message, *f_args, **f_kwargs):
    pass

@check_function
def order_check(name, floor, min_, max_):
    pass
NDIM_MAX = 32

@check_function
def check_valid_dims(dims, name):
    pass

@defines_strategy()
def array_shapes(*, min_dims: int=1, max_dims: int | None=None, min_side: int=1, max_side: int | None=None) -> st.SearchStrategy[Shape]:
    """Return a strategy for array shapes (tuples of int >= 1).

    * ``min_dims`` is the smallest length that the generated shape can possess.
    * ``max_dims`` is the largest length that the generated shape can possess,
      defaulting to ``min_dims + 2``.
    * ``min_side`` is the smallest size that a dimension can possess.
    * ``max_side`` is the largest size that a dimension can possess,
      defaulting to ``min_side + 5``.
    """
    pass

@defines_strategy()
def valid_tuple_axes(ndim: int, *, min_size: int=0, max_size: int | None=None) -> st.SearchStrategy[tuple[int, ...]]:
    """
    All tuples will have a length >= ``min_size`` and <= ``max_size``. The default
    value for ``max_size`` is ``ndim``.

    Examples from this strategy shrink towards an empty tuple, which render most
    sequential functions as no-ops.

    The following are some examples drawn from this strategy.

    .. code-block:: pycon

      >>> [valid_tuple_axes(3).example() for i in range(4)]
      [(-3, 1), (0, 1, -1), (0, 2), (0, -2, 2)]

    ``valid_tuple_axes`` can be joined with other strategies to generate
    any type of valid axis object, i.e. integers, tuples, and ``None``:

    .. code-block:: python

      any_axis_strategy = none() | integers(-ndim, ndim - 1) | valid_tuple_axes(ndim)
    """
    pass

@defines_strategy()
def broadcastable_shapes(shape: Shape, *, min_dims: int=0, max_dims: int | None=None, min_side: int=1, max_side: int | None=None) -> st.SearchStrategy[Shape]:
    """Return a strategy for shapes that are broadcast-compatible with the
    provided shape.

    Examples from this strategy shrink towards a shape with length ``min_dims``.
    The size of an aligned dimension shrinks towards size ``1``. The size of an
    unaligned dimension shrink towards ``min_side``.

    * ``shape`` is a tuple of integers.
    * ``min_dims`` is the smallest length that the generated shape can possess.
    * ``max_dims`` is the largest length that the generated shape can possess,
      defaulting to ``max(len(shape), min_dims) + 2``.
    * ``min_side`` is the smallest size that an unaligned dimension can possess.
    * ``max_side`` is the largest size that an unaligned dimension can possess,
      defaulting to 2 plus the size of the largest aligned dimension.

    The following are some examples drawn from this strategy.

    .. code-block:: pycon

        >>> [broadcastable_shapes(shape=(2, 3)).example() for i in range(5)]
        [(1, 3), (), (2, 3), (2, 1), (4, 1, 3), (3, )]

    """
    pass
_DIMENSION = '\\w+\\??'
_SHAPE = f'\\((?:{_DIMENSION}(?:,{_DIMENSION}){{0,31}})?\\)'
_ARGUMENT_LIST = f'{_SHAPE}(?:,{_SHAPE})*'
_SIGNATURE = f'^{_ARGUMENT_LIST}->{_SHAPE}$'
_SIGNATURE_MULTIPLE_OUTPUT = f'^{_ARGUMENT_LIST}->{_ARGUMENT_LIST}$'

class _GUfuncSig(NamedTuple):
    input_shapes: tuple[Shape, ...]
    result_shape: Shape

def _hypothesis_parse_gufunc_signature(signature):
    pass

@defines_strategy()
def mutually_broadcastable_shapes(*, num_shapes: UniqueIdentifier | int=not_set, signature: UniqueIdentifier | str=not_set, base_shape: Shape=(), min_dims: int=0, max_dims: int | None=None, min_side: int=1, max_side: int | None=None) -> st.SearchStrategy[BroadcastableShapes]:
    """
    Return a strategy for a specified number of shapes N that are
    mutually-broadcastable with one another and with the provided base shape.

    * ``num_shapes`` is the number of mutually broadcast-compatible shapes to generate.
    * ``base_shape`` is the shape against which all generated shapes can broadcast.
      The default shape is empty, which corresponds to a scalar and thus does
      not constrain broadcasting at all.
    * ``min_dims`` is the smallest length that the generated shape can possess.
    * ``max_dims`` is the largest length that the generated shape can possess,
      defaulting to ``max(len(shape), min_dims) + 2``.
    * ``min_side`` is the smallest size that an unaligned dimension can possess.
    * ``max_side`` is the largest size that an unaligned dimension can possess,
      defaulting to 2 plus the size of the largest aligned dimension.

    The strategy will generate a :obj:`python:typing.NamedTuple` containing:

    * ``input_shapes`` as a tuple of the N generated shapes.
    * ``result_shape`` as the resulting shape produced by broadcasting the N shapes
      with the base shape.

    The following are some examples drawn from this strategy.

    .. code-block:: pycon

        >>> # Draw three shapes where each shape is broadcast-compatible with (2, 3)
        ... strat = mutually_broadcastable_shapes(num_shapes=3, base_shape=(2, 3))
        >>> for _ in range(5):
        ...     print(strat.example())
        BroadcastableShapes(input_shapes=((4, 1, 3), (4, 2, 3), ()), result_shape=(4, 2, 3))
        BroadcastableShapes(input_shapes=((3,), (1, 3), (2, 3)), result_shape=(2, 3))
        BroadcastableShapes(input_shapes=((), (), ()), result_shape=())
        BroadcastableShapes(input_shapes=((3,), (), (3,)), result_shape=(3,))
        BroadcastableShapes(input_shapes=((1, 2, 3), (3,), ()), result_shape=(1, 2, 3))
    """
    pass

class MutuallyBroadcastableShapesStrategy(st.SearchStrategy):

    def __init__(self, num_shapes, signature=None, base_shape=(), min_dims=0, max_dims=None, min_side=1, max_side=None):
        super().__init__()
        self.base_shape = base_shape
        self.side_strat = st.integers(min_side, max_side)
        self.num_shapes = num_shapes
        self.signature = signature
        self.min_dims = min_dims
        self.max_dims = max_dims
        self.min_side = min_side
        self.max_side = max_side
        self.size_one_allowed = self.min_side <= 1 <= self.max_side

    def do_draw(self, data):
        pass

    def _draw_core_dimensions(self, data):
        pass

    def _draw_loop_dimensions(self, data, use=None):
        pass

class BasicIndexStrategy(st.SearchStrategy):

    def __init__(self, shape, min_dims, max_dims, allow_ellipsis, allow_newaxis, allow_fewer_indices_than_dims):
        super().__init__()
        self.shape = shape
        self.min_dims = min_dims
        self.max_dims = max_dims
        self.allow_ellipsis = allow_ellipsis
        self.allow_newaxis = allow_newaxis
        self.allow_fewer_indices_than_dims = allow_fewer_indices_than_dims

    def do_draw(self, data):
        pass