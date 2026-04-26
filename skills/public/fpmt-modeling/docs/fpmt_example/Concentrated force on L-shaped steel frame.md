*UNIT, system=SI_m
*SEQUENCES
	*SEQUENCE, name=USER_1, type=USER
		0, 0
		20, -500000
*MATERIALS
	*MATERIAL, name=BILH
		*BEHAVIOR, type=DENS
			7850
		*BEHAVIOR, type=BILH
			LE, 2.1e+11, 0.3
			NONH, 2.5e+08
*SECTIONS
	*SECTION, family=BEAM, name=rectangular, type=HOMOGENEOUS
		*REGION, type=RECT
			NU, 0.3
			MATERIAL, BILH
			SHAPE, 0.25, 0.25
			INTPOINT, 5, 5
			PRESTRESS, 0
*ELEMENTS
	*ELEMENT, family=Beam, name=FIBERBEAM2_1, type=FIBERBEAM2
		*BEHAVIOR, type=ERASED
			0
*STEPS
	*STEP, name=Step_initial, type=INITIAL
	*STEP, name=Step_2, type=GENERAL
		*PARAM, type=Time_Step_Control
			TIME, 20, OFF, 0.0001
			CHECK, ON, 1000
		*PARAM, type=Damping_Control
			DAMP, ON, 5, 0
		*PARAM, type=MassScaling_Control
			DISABLE
		*PARAM, type=Output_Control
			BYFRAME, 100
			OUTPUT, UT, S, E, TF
*COMPONENTS
	*COMPONENT, name=组件1
		*PARTICLE
			0, 0, 0, 0
			1, 10, 0, 0
			2, 1, 0, 0
			3, 2, 0, 0
			4, 3, 0, 0
			5, 4, 0, 0
			6, 5, 0, 0
			7, 6, 0, 0
			8, 7, 0, 0
			9, 8, 0, 0
			10, 9, 0, 0
			11, 10, 10, 0
			12, 10, 1, 0
			13, 10, 2, 0
			14, 10, 3, 0
			15, 10, 4, 0
			16, 10, 5, 0
			17, 10, 6, 0
			18, 10, 7, 0
			19, 10, 8, 0
			20, 10, 9, 0
		*ELEMENT, elemtypename=FIBERBEAM2_1
			0, 0, 2
			1, 2, 3
			2, 3, 4
			3, 4, 5
			4, 5, 6
			5, 6, 7
			6, 7, 8
			7, 8, 9
			8, 9, 10
			9, 10, 1
			10, 1, 12
			11, 12, 13
			12, 13, 14
			13, 14, 15
			14, 15, 16
			15, 16, 17
			16, 17, 18
			17, 18, 19
			18, 19, 20
			19, 20, 11
		*SETSECTION
			SET, MeshObjectSet7, rectangular
			SET, MeshObjectSet8, rectangular
		*SETORIENTATION
		*SET, internal=0, name=MeshObjectSet8, type=MESH_ELEMENT
			17, 16, 19, 18, 13, 12, 15, 14, 11, 10
		*SET, internal=0, name=MeshObjectSet7, type=MESH_ELEMENT
			1, 0, 3, 2, 9, 8, 5, 4, 7, 6
*ASSEMBLY
	*COMPONENTINSTANCE, component=组件1, name=组件1-1
		*TRANSFORM
			1, 0, 0, 0
			0, 1, 0, 0
			0, 0, 1, 0
	*SET, internal=0, name=对象组26, type=MESH_PARTICLE
		组件1-1, 16
	*SET, internal=0, name=对象组25, type=MESH_PARTICLE
		组件1-1, 11, 0
*ENGELEMENTS
*PARTIADDPROPS
*COORDINATES
*FUNCTIONS
*FRACTURES
*LOADS
	*LOAD, end_step=NULL, name=CF_1, start_step=Step_2, type=CF
		SET, 对象组26
		VALUE, 0, 0, -500000, 0, 0, 0
		AMPLITUDE, RAMP
		COR, Global
*BOUNDARYS
	*BOUNDARY, end_step=NULL, name=D_1, start_step=Step_2, type=D
		SET, 对象组25
		VALUE, 0, 0, 0, 0, 0, 0
		AMPLITUDE, INSTANT
		COR, Global
*CONSTRAINTS
