"""
Markdown Decision Process (MDP): A framework for analyzing, generating, and optimizing 
Markdown documents through the lens of decision theory and probabilistic modeling.
"""

from importlib import import_module as _import_module
from typing import TYPE_CHECKING as _TYPE_CHECKING

__version__ = "2026.12.29"

from .markchain import MarkChain
from .policy_optimizer import PolicyOptimizer
from .state_space import StateSpace
from .belief_updater import BeliefUpdater
from .markdown_agent import MarkdownAgent
from .document import Document
from .transformations import (
    Transformation,
    HeadingLevelTransformation,
    ListFormatTransformation,
    CodeBlockFormatTransformation,
    LinkFormatTransformation,
    TableFormatTransformation,
    TextStyleTransformation,
    TransformationPipeline,
    split_paragraph,
    merge_paragraphs,
    normalize_headings,
    change_heading_level
)
from .pandoc import (
    PandocConverter,
    check_pandoc_installed,
    get_pandoc_version,
    get_supported_formats,
    convert_document,
    convert_with_transformations,
    extract_metadata,
    apply_template,
    PandocNotFoundError
)
from .quality import DocumentQuality

if _TYPE_CHECKING:
    from .visualization import (
        plot_document_metrics,
        plot_transitions,
        plot_document_structure,
        plot_readability_comparison,
        plot_filtered_state_space
    )
    from .animations import (
        DocumentEvolutionAnimator,
        StateSpaceEvolutionAnimator,
        MarkChainGenerationAnimator,
        BeliefStateAnimator,
        create_comprehensive_animation
    )

_LAZY_EXPORTS = {
    "visualization": ".visualization",
    "animations": ".animations",
    "plot_document_metrics": ".visualization",
    "plot_transitions": ".visualization",
    "plot_document_structure": ".visualization",
    "plot_readability_comparison": ".visualization",
    "plot_filtered_state_space": ".visualization",
    "DocumentEvolutionAnimator": ".animations",
    "StateSpaceEvolutionAnimator": ".animations",
    "MarkChainGenerationAnimator": ".animations",
    "BeliefStateAnimator": ".animations",
    "create_comprehensive_animation": ".animations",
}

__all__ = [
    "MarkChain",
    "PolicyOptimizer",
    "StateSpace",
    "BeliefUpdater",
    "MarkdownAgent",
    "Document",
    "Transformation",
    "HeadingLevelTransformation",
    "ListFormatTransformation",
    "CodeBlockFormatTransformation",
    "LinkFormatTransformation",
    "TableFormatTransformation",
    "TextStyleTransformation",
    "TransformationPipeline",
    "split_paragraph",
    "merge_paragraphs",
    "normalize_headings",
    "change_heading_level",
    "plot_document_metrics",
    "plot_transitions",
    "plot_document_structure",
    "plot_readability_comparison",
    "plot_filtered_state_space",
    "PandocConverter",
    "check_pandoc_installed",
    "get_pandoc_version",
    "get_supported_formats",
    "convert_document",
    "convert_with_transformations",
    "extract_metadata",
    "apply_template",
    "PandocNotFoundError",
    "DocumentQuality",
    "DocumentEvolutionAnimator",
    "StateSpaceEvolutionAnimator",
    "MarkChainGenerationAnimator",
    "BeliefStateAnimator",
    "create_comprehensive_animation"
]


def __getattr__(name: str):
    """Load plotting and animation exports only when requested."""
    try:
        module = _LAZY_EXPORTS[name]
    except KeyError:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from None
    imported = _import_module(module, __name__)
    value = imported if name == module[1:] else getattr(imported, name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | _LAZY_EXPORTS.keys())
