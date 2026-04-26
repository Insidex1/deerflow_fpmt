*UNIT, system=SI_m
*SEQUENCES
*MATERIALS
	*MATERIAL, name=Material_1
		*BEHAVIOR, type=DENS
			0.000254
		*BEHAVIOR, type=LE
			1e+07, 0.3
*SECTIONS
	*SECTION, family=BEAM, name=sect_1, type=HOMOGENEOUS
		*REGION, type=RECT
			NU, 0.5
			MATERIAL, Material_1
			SHAPE, 1, 1
			INTPOINT, 4, 4
			PRESTRESS, 0
*ELEMENTS
	*ELEMENT, family=Beam, name=FIBERBEAM2_1, type=FIBERBEAM2
		*BEHAVIOR, type=ERASED
			0
*STEPS
	*STEP, name=Step_initial, type=INITIAL
	*STEP, name=Step_1, type=GENERAL
		*PARAM, type=Time_Step_Control
			TIME, 0.3, OFF, 1e-05
			CHECK, ON, 100
		*PARAM, type=Damping_Control
			DAMP, ON, 0.0001, 0
		*PARAM, type=MassScaling_Control
			DISABLE
		*PARAM, type=Output_Control
			BYFRAME, 100
			OUTPUT, UT, S, E
*COMPONENTS
	*COMPONENT, name=组件
		*PARTICLE
			0, 0, 0, 0
			1, 0.0770964, 3.92598, 0
			2, 0.308267, 7.84591, 0
			3, 0.693154, 11.7537, 0
			4, 1.23117, 15.6434, 0
			5, 1.92147, 19.509, 0
			6, 2.76301, 23.3445, 0
			7, 3.75448, 27.144, 0
			8, 4.89435, 30.9017, 0
			9, 6.18087, 34.6117, 0
			10, 7.61205, 38.2683, 0
			11, 9.18568, 41.866, 0
			12, 10.8993, 45.3991, 0
			13, 12.7504, 48.8621, 0
			14, 14.736, 52.2499, 0
			15, 16.853, 55.557, 0
			16, 19.0983, 58.7785, 0
			17, 21.4683, 61.9094, 0
			18, 23.9594, 64.9448, 0
			19, 26.5677, 67.8801, 0
			20, 29.2893, 70.7107, 0
		*ELEMENT, elemtypename=FIBERBEAM2_1
			0, 0, 1
			1, 1, 2
			2, 2, 3
			3, 3, 4
			4, 4, 5
			5, 5, 6
			6, 6, 7
			7, 7, 8
			8, 8, 9
			9, 9, 10
			10, 10, 11
			11, 11, 12
			12, 12, 13
			13, 13, 14
			14, 14, 15
			15, 15, 16
			16, 16, 17
			17, 17, 18
			18, 18, 19
			19, 19, 20
		*SETSECTION
			SET, elem_Set_1, sect_1
		*SETORIENTATION
		*SET, internal=1, name=elem_Set_1, type=MESH_ELEMENT
			18, 19, 16, 17, 14, 15, 12, 13, 10, 11, 8, 9, 6, 7, 4
			5, 2, 3, 0, 1
		*SET, internal=1, name=elem_Set_2, type=MESH_ELEMENT
			18, 19, 16, 17, 14, 15, 12, 13, 10, 11, 8, 9, 6, 7, 4
			5, 2, 3, 0, 1
*ASSEMBLY
	*COMPONENTINSTANCE, component=组件, name=组件-1
		*TRANSFORM
			1, 0, 0, 0
			0, 1, 0, 0
			0, 0, 1, 0
	*SET, internal=0, name=object9, type=MESH_PARTICLE
		组件-1, 3
	*SET, internal=0, name=object8, type=MESH_PARTICLE
		组件-1, 2
*ENGELEMENTS
*PARTIADDPROPS
*COORDINATES
*FUNCTIONS
*FRACTURES
*LOADS
	*LOAD, end_step=NULL, name=CF_2, start_step=Step_1, type=CF
		SET, object9
		VALUE, 0, 0, 300, 0, 0, 0
		AMPLITUDE, INSTANT
		COR, Global
*BOUNDARYS
	*BOUNDARY, end_step=NULL, name=D_2, start_step=Step_1, type=D
		SET, object8
		VALUE, 0, 0, 0, 0, 0, 0
		AMPLITUDE, INSTANT
		COR, Global
*CONSTRAINTS
