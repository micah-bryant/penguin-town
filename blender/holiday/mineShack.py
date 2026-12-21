"""The mine shack at Christmas, after the Mine Shack at the original's Christmas parties: big bulbs along every roof
edge and the awning as in 2012, the candy canes with red bows that stood by the door of 2008's gingerbread house, a
wreath on the lookout and one under the back gable, and a present beside the cart."""

from holiday.kit import GREEN, RED, bulbs_along, candy_cane, gable_edge, light_bow, light_present, light_wreath


def build(m):
    m.flare = 0.03  # as models/mineShack.py, so everything lines up
    front = -0.75
    with m.at(-0.1, 0.1):
        # The barn's roof, front and back (planks() in models/mineShack.py: 1.85 deep, its eaves at 1.15).
        for y, start in ((0.07 - 0.925 - 0.004, 0), (0.07 + 0.925 + 0.004, 3)):
            gable_edge(m, 1.24, 0.8, 0.1, y, 1.15, start)
        # The lean-tos: along the front and back edges and down the eave.
        for side, wide, low, high in ((-1, 0.4, 0.72, 1.05), (1, 0.6, 0.62, 1.0)):
            reach = wide + 0.12
            outer = (side * (0.58 + reach * 0.97), high + 0.03 - (high - low) * reach * 0.97 / wide - 0.012)
            inner = (side * 0.63, high + 0.03 - (high - low) * 0.05 / wide - 0.012)
            y0, y1 = 0.04 - 0.825 - 0.004, 0.04 + 0.825
            for y in (y0, y1 + 0.004):
                bulbs_along(m, [(inner[0], y, inner[1]), (outer[0], y, outer[1])], droop=0.02, start=1)
            spans = m.q(4, 2)
            bulbs_along(m, [(outer[0], y0 + (y1 - y0) * i / spans, outer[1]) for i in range(spans + 1)], droop=0.03, start=4)
        # The lookout's roof, front and back.
        with m.at(0.18, 0.28, 1.6, lean=2):
            for y, start in ((-0.304, 2), (0.304, 5)):
                gable_edge(m, 0.42, 0.22, 0.1, y, 0.72, start)
            with m.at(0, -0.23, 0.8):
                light_wreath(m, 0.055)

        with m.at(y=front):
            # Under the awning's edge, above the way in.
            bulbs_along(m, [(-0.34, -0.215, 0.77), (0.34, -0.215, 0.77)], droop=0, spacing=m.q(0.1, 0.17), start=6, wire=False)
            # Candy canes with bows either side of the way in, hooks turned out toward the yard, so they hang over
            # neither the way in nor the windows.
            for side in (-1, 1):
                with m.at(side * 0.33, -0.11, 0, turn=90):
                    candy_cane(m, 0.7, 0.03, steps=m.q(48, 12), sides=m.q(10, 4))
                with m.at(side * 0.33, -0.145, 0.42):
                    light_bow(m, 0.13)
            # A present beside the cart.
            with m.at(-0.5, -0.36, 0, turn=12):
                light_present(m, 0.17, GREEN, RED)
        # A wreath under the peak of the back gable (the barn's back wall is 1.65 behind its front).
        with m.at(0, front + 1.65 + 0.02, 1.62, turn=180):
            light_wreath(m, 0.09)
