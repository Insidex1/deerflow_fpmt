*SEQUENCES
*MATERIALS
	*MATERIAL, name=LE
		*BEHAVIOR, type=DENS
			7850
		*BEHAVIOR, type=LE
			1.283e+11, 0.3
*SECTIONS
	*SECTION, family=TRUSS, name=Section_1, type=HOMOGENEOUS
		*REGION, type=AREA
			NU, 0.5
			MATERIAL, LE
			SHAPE, 7.85e-07
*ELEMENTS
	*ELEMENT, family=Truss, name=CABLE2_1, type=CABLE2
*STEPS
	*STEP, name=Step_initial, type=INITIAL
*COMPONENTS
	*COMPONENT, name=组件1
		*PARTICLE
			0,0.4,0.0,0.0
			1,0.4,0.4,0.014
			2,0.8,0.0,0.0
			3,0.8,0.4,0.029
			4,1.2,0.0,0.0
			5,1.2,0.4,0.043
			6,0.0,0.4,0.0
			7,2.0,0.4,0.072
			8,0.0,0.8,0.0
			9,0.4,0.8,0.029
			10,0.8,0.8,0.058
			11,1.2,0.8,0.086
			12,2.0,0.8,0.144
			13,0.0,1.2,0.0
			14,0.4,1.2,0.043
			15,0.8,1.2,0.086
			16,1.2,1.2,0.13
			17,2.0,1.2,0.216
			18,0.0,1.6,0.0
			19,0.4,1.6,0.058
			20,0.8,1.6,0.115
			21,1.2,1.6,0.173
			22,2.0,1.6,0.288
			23,0.4,2.5,0.09
			24,0.8,2.5,0.18
			25,1.2,2.5,0.27
		*ELEMENT,elemtypename=CABLE2_1
			0, 0,1
			1, 2,3
			2, 4,5
			3, 6,1
			4, 3,1
			5, 3,5
			6, 5,7
			7, 8,9
			8, 9,10
			9, 10,11
			10, 11,12
			11, 13,14
			12, 14,15
			13, 15,16
			14, 16,17
			15, 18,19
			16, 19,20
			17, 20,21
			18, 21,22
			19, 1,9
			20, 9,14
			21, 14,19
			22, 19,23
			23, 3,10
			24, 10,15
			25, 15,20
			26, 20,24
			27, 5,11
			28, 11,16
			29, 16,21
			30, 21,25
		*SET, internal=0, name=MeshObjectSet288, type=MESH_ELEMENT
			8
		*SET, internal=0, name=MeshObjectSet289, type=MESH_ELEMENT
			23
		*SET, internal=0, name=MeshObjectSet290, type=MESH_ELEMENT
			7
		*SET, internal=0, name=MeshObjectSet291, type=MESH_ELEMENT
			26
		*SET, internal=0, name=MeshObjectSet292, type=MESH_ELEMENT
			10
		*SET, internal=0, name=MeshObjectSet293, type=MESH_ELEMENT
			25
		*SET, internal=0, name=MeshObjectSet294, type=MESH_ELEMENT
			9
		*SET, internal=0, name=MeshObjectSet295, type=MESH_ELEMENT
			12
		*SET, internal=0, name=MeshObjectSet296, type=MESH_ELEMENT
			11
		*SET, internal=0, name=MeshObjectSet297, type=MESH_ELEMENT
			14
		*SET, internal=0, name=MeshObjectSet298, type=MESH_ELEMENT
			13
		*SET, internal=0, name=MeshObjectSet299, type=MESH_ELEMENT
			16
		*SET, internal=0, name=MeshObjectSet300, type=MESH_ELEMENT
			15
		*SET, internal=0, name=MeshObjectSet301, type=MESH_ELEMENT
			0
		*SET, internal=0, name=MeshObjectSet302, type=MESH_ELEMENT
			18
		*SET, internal=0, name=MeshObjectSet303, type=MESH_ELEMENT
			2
		*SET, internal=0, name=MeshObjectSet304, type=MESH_ELEMENT
			17
		*SET, internal=0, name=MeshObjectSet305, type=MESH_ELEMENT
			1
		*SET, internal=0, name=MeshObjectSet306, type=MESH_ELEMENT
			28
		*SET, internal=0, name=MeshObjectSet307, type=MESH_ELEMENT
			27
		*SET, internal=0, name=MeshObjectSet308, type=MESH_ELEMENT
			30
		*SET, internal=0, name=MeshObjectSet309, type=MESH_ELEMENT
			29
		*SET, internal=0, name=MeshObjectSet310, type=MESH_ELEMENT
			20
		*SET, internal=0, name=MeshObjectSet311, type=MESH_ELEMENT
			4
		*SET, internal=0, name=MeshObjectSet312, type=MESH_ELEMENT
			19
		*SET, internal=0, name=MeshObjectSet313, type=MESH_ELEMENT
			3
		*SET, internal=0, name=MeshObjectSet314, type=MESH_ELEMENT
			22
		*SET, internal=0, name=MeshObjectSet315, type=MESH_ELEMENT
			6
		*SET, internal=0, name=MeshObjectSet316, type=MESH_ELEMENT
			21
		*SET, internal=0, name=MeshObjectSet317, type=MESH_ELEMENT
			5
		*SET, internal=0, name=MeshObjectSet318, type=MESH_ELEMENT
			24
		*SETSECTION
			SET, MeshObjectSet288, Section_1
			SET, MeshObjectSet289, Section_1
			SET, MeshObjectSet290, Section_1
			SET, MeshObjectSet291, Section_1
			SET, MeshObjectSet292, Section_1
			SET, MeshObjectSet293, Section_1
			SET, MeshObjectSet294, Section_1
			SET, MeshObjectSet295, Section_1
			SET, MeshObjectSet296, Section_1
			SET, MeshObjectSet297, Section_1
			SET, MeshObjectSet298, Section_1
			SET, MeshObjectSet299, Section_1
			SET, MeshObjectSet300, Section_1
			SET, MeshObjectSet301, Section_1
			SET, MeshObjectSet302, Section_1
			SET, MeshObjectSet303, Section_1
			SET, MeshObjectSet304, Section_1
			SET, MeshObjectSet305, Section_1
			SET, MeshObjectSet306, Section_1
			SET, MeshObjectSet307, Section_1
			SET, MeshObjectSet308, Section_1
			SET, MeshObjectSet309, Section_1
			SET, MeshObjectSet310, Section_1
			SET, MeshObjectSet311, Section_1
			SET, MeshObjectSet312, Section_1
			SET, MeshObjectSet313, Section_1
			SET, MeshObjectSet314, Section_1
			SET, MeshObjectSet315, Section_1
			SET, MeshObjectSet316, Section_1
			SET, MeshObjectSet317, Section_1
			SET, MeshObjectSet318, Section_1
*ASSEMBLY
*LOADS
*BOUNDARYS
*CONSTRAINTS
