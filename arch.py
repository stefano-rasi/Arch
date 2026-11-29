import math

import cadquery as cq

class RomanArch:
    SPAN = 80

    DEPTH = 20

    CUT_MARGIN = 0.001

    STONE_GAP = 0.1
    STONE_COUNT = 11

    PILLAR_WIDTH = 16
    PILLAR_HEIGHT = 40

    ARCH_THICKNESS = 12

    SUPPORT_WALL = 4
    SUPPORT_CLEARANCE = 0.3
    SUPPORT_SPOKE_COUNT = 5
    SUPPORT_SPOKE_WIDTH = 3

    def __init__(self):
        assert self.STONE_COUNT % 2 == 1, 'STONE_COUNT must be odd to have a keystone'

        self.arch_inner_radius = self.SPAN/2
        self.arch_outer_radius = self.arch_inner_radius + self.ARCH_THICKNESS

        self.stone_angle = math.pi/self.STONE_COUNT
        self.keystone_index = self.STONE_COUNT//2

        self.pillar_center_y = self.arch_inner_radius + self.PILLAR_WIDTH/2

        self.support_radius = self.arch_inner_radius - self.SUPPORT_CLEARANCE
        self.support_inner_radius = self.support_radius - self.SUPPORT_WALL
        self.support_spoke_length = self.support_inner_radius + self.SUPPORT_WALL/2
        self.support_spoke_angle = 180/(self.SUPPORT_SPOKE_COUNT + 1)

    def polar(self, radius, angle):
        return (radius*math.cos(angle), radius*math.sin(angle))

    def joint_angle(self, radius, angle, offset):
        return angle + math.asin(offset/radius)

    def d_shape(self, radius, height):
        return (
            cq.Workplane('YZ')
            .moveTo(-radius, 0)
            .lineTo(radius, 0)
            .lineTo(radius, height)
            .threePointArc((0, height + radius), (-radius, height))
            .close()
        )

    def stone(self, index):
        start_angle = index*self.stone_angle
        end_angle = start_angle + self.stone_angle
        mid_angle = start_angle + self.stone_angle/2

        start_offset = 0 if index == 0 else self.STONE_GAP/2
        end_offset = 0 if index == self.STONE_COUNT - 1 else self.STONE_GAP/2

        inner = self.arch_inner_radius
        outer = self.arch_outer_radius

        return (
            cq.Workplane('YZ')
            .moveTo(*self.polar(inner, self.joint_angle(inner, start_angle, start_offset)))
            .lineTo(*self.polar(outer, self.joint_angle(outer, start_angle, start_offset)))
            .threePointArc(
                self.polar(outer, mid_angle),
                self.polar(outer, self.joint_angle(outer, end_angle, -end_offset))
            )
            .lineTo(*self.polar(inner, self.joint_angle(inner, end_angle, -end_offset)))
            .threePointArc(
                self.polar(inner, mid_angle),
                self.polar(inner, self.joint_angle(inner, start_angle, start_offset))
            )
            .close()
            .extrude(self.DEPTH/2, both=True)
            .translate((0, 0, self.PILLAR_HEIGHT))
        )

    def stones(self):
        return [self.stone(index) for index in range(self.STONE_COUNT) if index != self.keystone_index]

    def keystone(self):
        return self.stone(self.keystone_index)

    def pillar(self, side):
        return (
            cq.Workplane('XY')
            .box(self.DEPTH, self.PILLAR_WIDTH, self.PILLAR_HEIGHT)
            .translate((0, side*self.pillar_center_y, self.PILLAR_HEIGHT/2))
        )

    def pillars(self):
        return [self.pillar(-1), self.pillar(1)]

    def support(self):
        outer = self.d_shape(self.support_radius, self.PILLAR_HEIGHT).extrude(self.DEPTH/2, both=True)

        inner = (
            self.d_shape(self.support_inner_radius, self.PILLAR_HEIGHT - self.SUPPORT_WALL)
            .extrude(self.DEPTH/2 + self.CUT_MARGIN, both=True)
            .translate((0, 0, self.SUPPORT_WALL))
        )

        beam = (
            cq.Workplane('XY')
            .box(self.DEPTH, self.support_inner_radius*2 + self.SUPPORT_WALL, self.SUPPORT_WALL)
            .translate((0, 0, self.PILLAR_HEIGHT))
        )

        support = outer.cut(inner).union(beam)

        for index in range(1, self.SUPPORT_SPOKE_COUNT + 1):
            support = support.union(self.spoke(index*self.support_spoke_angle))

        return support

    def spoke(self, angle):
        return (
            cq.Workplane('YZ')
            .center(self.support_spoke_length/2, 0)
            .rect(self.support_spoke_length, self.SUPPORT_SPOKE_WIDTH)
            .extrude(self.DEPTH/2, both=True)
            .rotate((0, 0, 0), (1, 0, 0), angle)
            .translate((0, 0, self.PILLAR_HEIGHT))
        )

WOOD = 'hsl(30, 25%, 40%)'
STONE = 'hsl(0, 0%, 75%)'

roman_arch = RomanArch()

show_object(roman_arch.pillars(), STONE)
show_object(roman_arch.stones(), STONE)
show_object(roman_arch.keystone(), STONE)
show_object(roman_arch.support(), WOOD)
