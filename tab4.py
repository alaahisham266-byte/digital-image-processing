
from morphology_tab import MorphologyTab


class Tab4(MorphologyTab):

    def __init__(self, parent):

        super().__init__(
            parent,
            operations=["Erosion", "Dilation", "Opening", "Closing"],
            title="Morphological Operations"
        )
